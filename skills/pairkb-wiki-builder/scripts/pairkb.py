#!/usr/bin/env python3
"""Create a local PairKB vault, register immutable originals, and check the Wiki."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urlsplit

from review import read_report, validate_analysis, validate_resolution


VERSION = "1.0.0"
ROOT_FILES = {".gitignore", "manifest.json", "index.md", "issues.md"}
TOPIC_DIRS = ("entities", "concepts", "synthesis", "comparisons")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
SHA256 = re.compile(r"[0-9a-f]{64}")
READY = "ready"
LINK = re.compile(r"\[[^\]\n]+\]\(\s*(<[^>\n]+>|[^\s)]+)(?:[ \t]+\"[^\"\n]*\")?\)")
HEADING = re.compile(r"^#{1,6} (ev-[a-z0-9]+(?:-[a-z0-9]+)*)\s*$", re.MULTILINE)
CLAIM = re.compile(r"^\s*-\s+\[(事实|推断|历史|冲突)\]\s+(.+)$")
LOCATOR = re.compile(r"^- Locator:\s+(\S.*)$", re.MULTILINE)
EXCERPT = re.compile(r"^- (?:Excerpt|Paraphrase):\s+(\S.*)$", re.MULTILINE)
IGNORED_RAW = ".pairkb/raw/"


def write_json(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        temporary_path = Path(temporary.name)
        try:
            content = json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
            temporary.write(content.encode("utf-8"))
            temporary.close()
            temporary_path.replace(path)
        finally:
            temporary_path.unlink(missing_ok=True)


def git(root, *args, check=True):
    return subprocess.run(
        ["git", "-C", str(root), *args], check=check, capture_output=True, encoding="utf-8"
    )


def covered_path(root, relative):
    path = root / relative
    resolved = path.resolve()
    if not resolved.is_relative_to(root):
        raise ValueError(f"path escapes vault: {relative}")
    if path != resolved:
        raise ValueError(f"use a direct vault path: {relative}")
    return path


def initialize(root):
    root.mkdir(parents=True, exist_ok=True)
    if any(root.iterdir()):
        raise ValueError(f"init requires an empty destination: {root}")
    git(root, "init", "--quiet")
    (root / ".gitignore").write_text("/.pairkb/\n", encoding="utf-8")
    (root / ".pairkb").mkdir()
    for directory in ("sources", *TOPIC_DIRS):
        (root / directory).mkdir()
    (root / "index.md").write_text("# Knowledge index\n", encoding="utf-8")
    (root / "issues.md").write_text("# Open issues and coverage\n", encoding="utf-8")
    write_json(root / "manifest.json", {"schema_version": 1, "sources": {}})
    print(f"Initialized {root}")


def manifest(root):
    return parse_manifest(covered_path(root, "manifest.json").read_text(encoding="utf-8"))


def parse_manifest(text):
    data = json.loads(text)
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("unsupported vault schema")
    if not isinstance(data.get("sources"), dict):
        raise ValueError("manifest requires a sources object")
    return data


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def raw_relative(source_id, version, name):
    extension = Path(name).suffix.lower()
    if not re.fullmatch(r"\.[a-z0-9]{1,16}", extension):
        extension = ""
    return f"{IGNORED_RAW}{source_id}/{version}/original{extension}"


def source_note(source_id, version):
    return f"sources/{source_id}/{version}.md"


def check_local_storage(root):
    if not (root / ".git").is_dir():
        raise ValueError("vault must have its own local Git repository")
    if git(root, "ls-files", "--", ".pairkb").stdout:
        raise ValueError("private .pairkb files are tracked or staged in Git")
    require_git_ignored(root, ".pairkb/raw/probe")


def require_git_ignored(root, relative):
    result = git(root, "check-ignore", "--quiet", relative, check=False)
    if result.returncode:
        raise ValueError(f"Git must ignore the private path {relative}")


def register(root, original, source_id, title, revision):
    if not SLUG.fullmatch(source_id) or not title.strip() or not revision.strip():
        raise ValueError("register requires a lowercase source slug, title and revision")
    original = original.expanduser().resolve(strict=True)
    if not original.is_file():
        raise ValueError("original must be a file")
    if original.is_relative_to(root):
        raise ValueError("register originals from outside the vault")
    check_local_storage(root)
    private = covered_path(root, ".pairkb")
    private.mkdir(exist_ok=True)
    lock = covered_path(root, ".pairkb/register.lock")
    try:
        lock.mkdir()
    except FileExistsError as exc:
        raise ValueError("a source registration is already active") from exc
    try:
        register_locked(root, private, original, source_id, title, revision)
    finally:
        lock.rmdir()


def register_locked(root, private, original, source_id, title, revision):
    data = manifest(root)
    with tempfile.TemporaryDirectory(dir=private) as temporary:
        copy = Path(temporary) / "original"
        shutil.copyfile(original, copy)
        version = digest(copy)
        source = data["sources"].setdefault(
            source_id, {"title": title, "current_version": None, "versions": {}}
        )
        if version in source["versions"]:
            previous = covered_path(root, source["versions"][version]["original"])
            if not previous.is_file() or digest(previous) != version:
                raise ValueError(f"existing snapshot is missing or changed: {source_id}@{version}")
            result = {"status": "unchanged", "version": version}
        else:
            relative = raw_relative(source_id, version, original.name)
            snapshot = covered_path(root, relative)
            snapshot.parent.mkdir(parents=True, exist_ok=True)
            if snapshot.exists():
                if not snapshot.is_file() or digest(snapshot) != version:
                    raise ValueError(f"snapshot path contains other bytes: {relative}")
            else:
                copy.replace(snapshot)
            source["versions"][version] = {
                "name": original.name,
                "original": relative,
                "revision": revision,
                "status": "pending",
            }
            write_json(root / "manifest.json", data)
            result = {"status": "pending", "version": version}
    result.update({"source_id": source_id, "note": source_note(source_id, version)})
    print(json.dumps(result, ensure_ascii=False))


def meaningful(data, key):
    return isinstance(data.get(key), str) and bool(data[key].strip())


def collect_sources(root, data, errors):
    notes = {}
    originals = {}
    current_notes = set()
    for source_id, source in data["sources"].items():
        if not SLUG.fullmatch(source_id) or not isinstance(source, dict):
            errors.append(f"invalid source ID or record: {source_id}")
            continue
        versions = source.get("versions")
        current = source.get("current_version")
        if not meaningful(source, "title") or not isinstance(versions, dict) or not versions:
            errors.append(f"{source_id}: source requires a title and versions")
            continue
        if "current_version" not in source or (
            current is not None and (not isinstance(current, str) or current not in versions)
        ):
            errors.append(f"{source_id}: unknown current version")
            current = None
        for version, record in versions.items():
            label = f"{source_id}@{version}"
            if not SHA256.fullmatch(version) or not isinstance(record, dict):
                errors.append(f"{label}: invalid version")
                continue
            if not all(meaningful(record, key) for key in ("name", "revision", "original")):
                errors.append(f"{label}: version requires name, revision and original")
                continue
            relative = raw_relative(source_id, version, record["name"])
            if relative != record["original"]:
                errors.append(f"{label}: unexpected original location")
                continue
            snapshot = covered_path(root, relative)
            if not snapshot.is_file() or digest(snapshot) != version:
                errors.append(f"{label}: original is missing or hash mismatches")
            originals[relative] = label

            status = record.get("status")
            if status == READY:
                note = source_note(source_id, version)
                notes[note] = (relative, version == current)
                if version == current:
                    current_notes.add(note)
            elif status != "blocked" or not meaningful(record, "issue"):
                errors.append(f"{label}: finish registration as ready or blocked with an issue")
            if version == current and status != READY:
                errors.append(f"{label}: current version is not ready")
    return notes, originals, current_notes


def local_links(root, page, body, errors):
    for match in LINK.finditer(body):
        value = match[1].strip("<>")
        try:
            url = urlsplit(value)
            if url.scheme or url.netloc:
                continue
            path = Path(unquote(url.path))
            if path.is_absolute():
                raise ValueError("absolute link")
            target = (root / page).parent / path if url.path else root / page
            resolved = target.resolve()
            relative = resolved.relative_to(root).as_posix()
            if Path(relative).parts[:1] == (".git",):
                raise ValueError("Git internal path")
            if not resolved.is_file():
                errors.append(f"{page}: missing link target {value}")
                continue
            yield relative, unquote(url.fragment)
        except ValueError:
            errors.append(f"{page}: invalid local link {value}")


def evidence_headings(page, body, errors):
    headings = set()
    matches = list(HEADING.finditer(body))
    for position, match in enumerate(matches):
        anchor = match[1]
        if anchor in headings:
            errors.append(f"{page}: repeated evidence anchor {anchor}")
        end = matches[position + 1].start() if position + 1 < len(matches) else len(body)
        section = body[match.end():end]
        if not LOCATOR.search(section) or not EXCERPT.search(section):
            errors.append(f"{page}#{anchor}: add a locator and excerpt or paraphrase")
        headings.add(anchor)
    if not headings:
        errors.append(f"{page}: no evidence anchors")
    return headings


def check_claims(root, page, body, notes, anchors, errors):
    claims = {}
    for line_number, line in enumerate(body.splitlines(), 1):
        claim = CLAIM.match(line)
        if not claim:
            continue
        links = local_links(root, page, claim[2], errors=[])
        evidence = {(path, anchor) for path, anchor in links if anchor in anchors.get(path, ())}
        claims[str(line_number)] = sorted(f"{path}#{anchor}" for path, anchor in evidence)
        count = 2 if claim[1] == "冲突" else 1
        if len(evidence) < count:
            errors.append(f"{page}:{line_number}: needs {count} distinct evidence link(s)")
        if claim[1] in {"事实", "推断"} and any(not notes[path][1] for path, _ in evidence):
            errors.append(f"{page}:{line_number}: current claim references a noncurrent revision")

    if page != "index.md" and not claims:
        errors.append(f"{page}: add an evidence-backed claim")
    return claims


def git_changes(root):
    status = git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--no-renames")
    return {entry[3:]: entry[:2] for entry in status.stdout.split("\0") if entry}


def managed_path(path):
    directory, separator, _ = path.partition("/")
    return path in ROOT_FILES or bool(
        separator and directory in {"sources", *TOPIC_DIRS} and path.endswith(".md")
    )


def check_staged(changes):
    staged = False
    for path, status in sorted(changes.items()):
        if managed_path(path):
            if status[1] != " ":
                raise ValueError(f"stage the reviewed version of {path}")
            staged = True
        elif status[0] not in {" ", "?"}:
            raise ValueError(f"remove unrelated staged file from this publication: {path}")
    if not staged:
        raise ValueError("stage the reviewed Wiki changes before publication")


def check_staged_tree(root, tree, files):
    entries = git(root, "ls-tree", "-rz", tree).stdout.split("\0")
    staged = {}
    for entry in filter(None, entries):
        metadata, path = entry.split("\t", 1)
        if managed_path(path):
            mode, kind, blob = metadata.split()
            if kind != "blob" or mode not in {"100644", "100755"}:
                raise ValueError(f"stage a regular file for {path}")
            staged[path] = blob
    if staged.keys() != files.keys():
        difference = sorted(staged.keys() ^ files.keys())
        raise ValueError(f"staged Wiki paths differ from the reviewed files: {', '.join(difference)}")

    algorithm = "sha256" if len(tree) == 64 else "sha1"
    for path, contents in files.items():
        # Git's ordinary text conversion can normalize CRLF in the index.
        accepted = set()
        for data in (contents, contents.replace(b"\r\n", b"\n")):
            blob = f"blob {len(data)}\0".encode("ascii") + data
            accepted.add(hashlib.new(algorithm, blob).hexdigest())
        if staged[path] not in accepted:
            raise ValueError(f"staged contents differ from the reviewed file: {path}")


def retained_sources(root, sources, bodies):
    previous = git(root, "show", "HEAD:manifest.json", check=False)
    earlier = parse_manifest(previous.stdout)["sources"] if previous.returncode == 0 else {}
    for source_id, source in earlier.items():
        current = sources.get(source_id, {}).get("versions", {})
        for version, old in source["versions"].items():
            record = current.get(version)
            if record is None or any(record.get(key) != old.get(key) for key in ("original", "revision", "name")):
                raise ValueError(f"{source_id}@{version}: retain every published original and its identity")
            if old["status"] != READY:
                continue
            path = source_note(source_id, version)
            if record["status"] != READY or path not in bodies:
                raise ValueError(f"{path}: retain the published evidence note")
            prior_note = git(root, "show", f"HEAD:{path}").stdout.rstrip()
            proposed = bodies[path].rstrip()
            if proposed == prior_note:
                continue
            prefix = prior_note + "\n"
            if not proposed.startswith(prefix) or not HEADING.match(proposed[len(prefix):].lstrip()):
                raise ValueError(f"{path}: preserve published evidence and append new anchors")
    return earlier


def review_plan(root, data, notes, anchors, claims, resolution, hashes, changes, bodies):
    changed = changes.keys()
    ignored = git(
        root, "ls-files", "--others", "--ignored", "--exclude-standard", "-z", "--",
        "manifest.json", "index.md", "issues.md", "sources", *TOPIC_DIRS,
    )
    ignored_files = set(ignored.stdout.split("\0"))
    hidden = ignored_files & {"manifest.json", "index.md", "issues.md", *notes, *claims}
    if hidden:
        raise ValueError(f"Git must track the proposed vault files: {', '.join(sorted(hidden))}")
    prior_sources = retained_sources(root, data["sources"], bodies)
    activated = {
        source_note(source_id, source["current_version"])
        for source_id, source in data["sources"].items()
        if source["current_version"]
        and source["current_version"] != prior_sources.get(source_id, {}).get("current_version")
    }

    revised_notes = (changed | activated) & anchors.keys()
    source_anchors = {note: anchors[note].copy() for note in revised_notes}
    relevant_refs = {ref for gap in resolution["gaps"] for ref in gap["evidence"]}
    pages = {}
    for page, assertions in sorted(claims.items()):
        cited = {ref for refs in assertions.values() for ref in refs}
        cites_revised_note = any(ref.split("#", 1)[0] in revised_notes for ref in cited)
        if assertions and (page in changed or cites_revised_note):
            pages[page] = {
                "sha256": hashes[page],
                "claims": assertions,
            }
            relevant_refs.update(cited)
    for ref in relevant_refs:
        note, anchor = ref.split("#", 1)
        source_anchors.setdefault(note, set()).add(anchor)

    sources = {
        note: {
            "original": notes[note][0],
            "sha256": hashes[note],
            "anchors": sorted(expected),
        }
        for note, expected in sorted(source_anchors.items())
    }
    return {
        "manifest_sha256": hashes["manifest.json"],
        "issues_sha256": hashes["issues.md"],
        "extraction_sha256": hashes["extraction.json"],
        "resolution_sha256": hashes["resolution.json"],
        "sources": sources,
        "pages": pages,
    }


def lint(root, build=None, plan_only=False, staged=False, tree=None):
    if staged and build is None:
        raise ValueError("--staged requires --build")
    check_local_storage(root)
    manifest_bytes = covered_path(root, "manifest.json").read_bytes()
    files = {"manifest.json": manifest_bytes}
    data = parse_manifest(manifest_bytes.decode("utf-8"))
    errors = []
    notes, originals, current_notes = collect_sources(root, data, errors)
    if not notes:
        errors.append("no ready source notes")
    topics = set()
    for directory in TOPIC_DIRS:
        for path in covered_path(root, directory).rglob("*.md"):
            relative = path.relative_to(root).as_posix()
            topics.add(relative)
            if not SLUG.fullmatch(path.stem):
                errors.append(f"{relative}: use a stable lowercase slug")
    source_files = {
        path.relative_to(root).as_posix()
        for path in covered_path(root, "sources").rglob("*.md")
    }
    for relative in sorted(source_files - notes.keys()):
        errors.append(f"{relative}: source note has no ready manifest version")

    bodies = {}
    for relative in sorted({"index.md", "issues.md", *notes, *topics}):
        path = covered_path(root, relative)
        if path.is_file():
            files[relative] = path.read_bytes()
            bodies[relative] = files[relative].decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
        else:
            errors.append(f"{relative}: missing file")
    anchors = {
        note: evidence_headings(note, bodies[note], errors)
        for note in notes
        if note in bodies
    }

    claims = {}
    for page, body in bodies.items():
        links = set(local_links(root, page, body, errors))
        for target, anchor in sorted(links):
            if target.startswith(IGNORED_RAW) and target not in originals:
                errors.append(f"{page}: link to unregistered original {target}")
            if target in notes and anchor and anchor not in anchors.get(target, ()):
                errors.append(f"{page}: unknown evidence anchor {target}#{anchor}")
        if page in notes and notes[page][0] not in {target for target, _ in links}:
            errors.append(f"{page}: link the exact original snapshot")
        if page == "index.md":
            for missing in sorted((current_notes | topics) - {target for target, _ in links}):
                errors.append(f"index.md: missing link to {missing}")
        if page in topics or page == "index.md":
            claims[page] = check_claims(root, page, body, notes, anchors, errors)

    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    if build is not None:
        if not SLUG.fullmatch(build):
            raise ValueError("build requires a lowercase slug")
        directory = f".pairkb/reviews/{build}"
        report_paths = {}
        for name in ("extraction", "resolution", "analysis"):
            relative = f"{directory}/{name}.json"
            require_git_ignored(root, relative)
            report_paths[name] = covered_path(root, relative)
        hashes = {path: hashlib.sha256(contents).hexdigest() for path, contents in files.items()}
        extraction, hashes["extraction.json"] = read_report(report_paths["extraction"])
        resolution, hashes["resolution.json"] = read_report(report_paths["resolution"])
        validate_resolution(extraction, resolution, anchors, bodies["issues.md"])
        changes = git_changes(root)
        plan = review_plan(root, data, notes, anchors, claims, resolution, hashes, changes, bodies)
        if plan_only:
            print(json.dumps(plan, ensure_ascii=False, indent=2))
            return 0
        analysis, _ = read_report(report_paths["analysis"])
        validate_analysis(plan, analysis)
        if staged:
            check_staged(changes)
            files[".gitignore"] = covered_path(root, ".gitignore").read_bytes()
            check_staged_tree(root, tree or git(root, "write-tree").stdout.strip(), files)
            print("Staged Wiki files match the reviewed worktree")
        print(f"Review passed: {len(plan['sources'])} source notes, {len(plan['pages'])} claim pages")
    print(f"Lint passed: {len(notes)} source notes, {len(topics)} topic pages")
    return 0


def publish(root, build, message):
    check_local_storage(root)
    if not SLUG.fullmatch(build) or not message.strip():
        raise ValueError("publish requires a lowercase build ID and a commit message")

    branch = git(root, "symbolic-ref", "--quiet", "HEAD", check=False).stdout.strip()
    head = git(root, "rev-parse", "--verify", "HEAD", check=False)
    parent = head.stdout.strip() if head.returncode == 0 else None
    trailer = f"PairKB-Build: {build}"
    if parent:
        previous_message = git(root, "show", "-s", "--format=%B", parent).stdout
        if previous_message.rstrip().splitlines()[-1:] == [trailer]:
            if any(managed_path(path) or status[0] not in {" ", "?"}
                   for path, status in git_changes(root).items()):
                raise ValueError(f"build {build} was published already; use a new build ID")
            print(f"Already published {build}: {parent}")
            return 0

    tree = git(root, "write-tree").stdout.strip()
    result = lint(root, build, staged=True, tree=tree)
    if result:
        return result
    if git(root, "write-tree").stdout.strip() != tree:
        raise ValueError("Git index changed during review; rerun publish")
    identity = ()
    if any(git(root, "var", f"GIT_{role}_IDENT", check=False).returncode
           for role in ("AUTHOR", "COMMITTER")):
        identity = ("-c", "user.name=PairKB", "-c", "user.email=pairkb@localhost")
    parents = ("-p", parent) if parent else ()
    commit = git(root, *identity, "commit-tree", tree, *parents, "-m", message, "-m", trailer).stdout.strip()
    current_branch = git(root, "symbolic-ref", "--quiet", "HEAD", check=False).stdout.strip()
    if current_branch != branch:
        raise ValueError("Git branch changed during review; rerun publish")
    git(root, "update-ref", "--no-deref", "-m", f"pairkb publish {build}",
        branch or "HEAD", commit, parent or ("0" * len(tree)))
    print(f"Published {build}: {commit}")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=f"PairKB Wiki Builder {VERSION}")
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("init", "register", "lint", "review-plan", "publish"):
        command_parser = commands.add_parser(command)
        command_parser.add_argument("vault", type=Path)
        if command == "register":
            command_parser.add_argument("original", type=Path)
            command_parser.add_argument("--source-id", required=True)
            command_parser.add_argument("--title", required=True)
            command_parser.add_argument("--revision", required=True)
        if command in {"lint", "review-plan", "publish"}:
            command_parser.add_argument(
                "--build", required=command != "lint",
                help="review record ID under .pairkb/reviews",
            )
        if command == "publish":
            command_parser.add_argument("-m", "--message", default="Publish reviewed Wiki")
        if command == "lint":
            command_parser.add_argument(
                "--staged", action="store_true",
                help="verify the Git index is ready to publish the reviewed build",
            )
    args = parser.parse_args()
    root = args.vault.expanduser().resolve()
    try:
        if args.command == "init":
            initialize(root)
        elif args.command == "register":
            register(root, args.original, args.source_id, args.title, args.revision)
        elif args.command == "publish":
            return publish(root, args.build, args.message)
        else:
            return lint(
                root, args.build, plan_only=args.command == "review-plan",
                staged=getattr(args, "staged", False),
            )
    except subprocess.CalledProcessError as error:
        print(error.stderr.strip() or str(error), file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
