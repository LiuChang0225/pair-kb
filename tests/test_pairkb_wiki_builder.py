"""Run with python -m unittest discover -s tests."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


DEFAULT_SKILL = Path(__file__).resolve().parents[1] / "skills" / "pairkb-wiki-builder"
SCRIPT = Path(os.environ.get("PAIRKB_SKILL_PATH", DEFAULT_SKILL)) / "scripts" / "pairkb.py"
TOPIC = "concepts/operating-gap.md"
QUESTION = "Which operating-air-gap limit applies at 85 C?"


class WikiBuilderTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="pairkb-regression-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.vault = self.root / "wiki"
        self.env = dict(
            os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1",
            GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(self.root / "empty-gitconfig"),
        )
        (self.root / "empty-gitconfig").touch()
        self.build = "review-a"
        self.cli("init")
        self.a = self.source("spec", "A", "规格页：0.60-0.90 mm at 23 C.")
        self.report = self.source("test", "R1", "Mounting clearance: 0.80 mm at 85 C.")
        self.compile(self.a, "0.60-0.90")
        self.ledger(self.a)

    @property
    def records(self):
        return f".pairkb/reviews/{self.build}"

    def call(self, *args, expected=0, contains=None, env=None):
        result = subprocess.run(
            args, capture_output=True, encoding="utf-8", env=env or self.env, timeout=30,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        if contains:
            self.assertIn(contains, result.stdout + result.stderr)
        return result.stdout

    def cli(self, command, *args, **kwargs):
        return self.call(sys.executable, str(SCRIPT), command, str(self.vault), *args, **kwargs)

    def git(self, *args, **kwargs):
        return self.call("git", "-C", str(self.vault), *args, **kwargs)

    def write(self, relative, text):
        path = self.vault / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def save(self, relative, value):
        self.write(relative, json.dumps(value, ensure_ascii=False, indent=2) + "\n")

    def load(self, relative):
        return json.loads((self.vault / relative).read_text(encoding="utf-8"))

    def source(self, slug, revision, excerpt):
        source = self.root / f"{slug}-{revision}.md"
        source.write_text("# Source\n\n" + excerpt + "\n", encoding="utf-8")
        args = (str(source), "--source-id", slug, "--title", "工程资料", "--revision", revision)
        registered = json.loads(self.cli("register", *args))
        self.assertEqual(json.loads(self.cli("register", *args))["status"], "unchanged")
        manifest = self.load("manifest.json")
        entry = manifest["sources"][slug]
        version = registered["version"]
        entry["current_version"] = version
        record = entry["versions"][version]
        record["status"] = "ready"
        self.save("manifest.json", manifest)
        path = registered["note"]
        body = (f"# Evidence {revision}\n\n[Original](../../{record['original']})\n\n"
                f"### ev-value\n\n- Locator: line 3\n- Excerpt: {excerpt}\n")
        self.write(path, body)
        return f"{path}#ev-value"

    def compile(self, current, value, old=None):
        sources = (current.split("#")[0], self.report.split("#")[0])
        self.write("index.md", f"# Wiki\n\n- [Spec]({sources[0]})\n- [Test]({sources[1]})\n- [Topic]({TOPIC})\n")
        body = (
            "# Operating air gap\n\n"
            f"- [事实] Spec gives {value} mm at 23 C. [Spec](../{current})\n"
            f"- [推断] A mounting clearance at 85 C cannot establish the operating gap. "
            f"[Spec](../{current}) and [Test](../{self.report})\n"
        )
        if old:
            body += f"- [历史] Revision A specified 0.60-0.90 mm at 23 C. [Spec A](../{old})\n"
        self.write(TOPIC, body)
        return body

    def ledger(self, current):
        self.save(f"{self.records}/extraction.json", {"gaps": [{"id": "gap-hot", "question": QUESTION}]})
        self.save(f"{self.records}/resolution.json", {
            "summary": "Compared operating specification and mounting test.",
            "gaps": [{
                "id": "gap-hot", "question": QUESTION, "status": "unresolvable",
                "checked_sources": [current.split("#")[0], self.report.split("#")[0]],
                "evidence": [current, self.report], "finding": "The two values have different scopes.",
                "needed_source": "Approved operating requirement at 85 C",
            }],
        })
        self.write("issues.md", "# Open issues\n\n- " + chr(96) + "gap-hot" + chr(96) +
                   " requires the approved hot operating limit.\n")

    def plan(self, **kwargs):
        output = self.cli("review-plan", "--build", self.build, **kwargs)
        return json.loads(output) if output else None

    def analyze(self, plan=None):
        plan = plan or self.plan()
        analysis = {key: value for key, value in plan.items() if key.endswith("_sha256")}
        analysis["sources"] = {}
        for path, entry in plan["sources"].items():
            original = (self.vault / entry["original"]).read_text(encoding="utf-8").splitlines()[2]
            analysis["sources"][path] = {
                "sha256": entry["sha256"], "anchors": {anchor: f"Line 3: {original}" for anchor in entry["anchors"]},
            }
        analysis["pages"] = {}
        for page, entry in plan["pages"].items():
            claims = {}
            for line, refs in entry["claims"].items():
                findings = []
                for ref in refs:
                    source, anchor = ref.split("#")
                    findings.append(analysis["sources"][source]["anchors"][anchor])
                text = (self.vault / page).read_text(encoding="utf-8").splitlines()[int(line) - 1]
                if "[事实]" in text or "[历史]" in text:
                    self.assertTrue(any(value in text and any(value in result for result in findings)
                                        for value in ("0.60-0.90", "0.70-0.90")))
                if "[推断]" in text:
                    self.assertTrue(any("23 C" in result for result in findings))
                    self.assertTrue(any("Mounting clearance" in result and "85 C" in result for result in findings))
                claims[line] = {"evidence": refs, "finding": " | ".join(findings)}
            analysis["pages"][page] = {"sha256": entry["sha256"], "claims": claims}
        self.save(f"{self.records}/analysis.json", analysis)
        return analysis

    def stage(self):
        self.git("add", "--", ".gitignore", "manifest.json", "index.md", "issues.md", "sources", "concepts")

    def publish(self, **kwargs):
        return self.cli("publish", "--build", self.build, **kwargs)

    def initial_publication(self):
        self.analyze()
        self.stage()
        self.publish(contains="Published review-a:")
        return self.git("rev-parse", "HEAD").strip()

    def test_version_initial_publish_and_idempotent_retry(self):
        self.call(sys.executable, str(SCRIPT), "--version", contains="1.0.0")
        self.cli("lint", contains="Lint passed")
        commit = self.initial_publication()
        self.assertEqual(self.git("ls-files", "--", ".pairkb"), "")
        self.assertIn("PairKB-Build: review-a", self.git("log", "-1", "--format=%B"))
        self.publish(contains=f"Already published review-a: {commit}")
        self.assertEqual(self.git("rev-list", "--count", "HEAD").strip(), "1")

    def test_incremental_publish_preserves_old_citation_and_unicode_manifest(self):
        first = self.initial_publication()
        self.build = "review-b"
        b = self.source("spec", "B", "规格页：0.70-0.90 mm at 23 C.")
        self.compile(b, "0.70-0.90", old=self.a)
        self.ledger(b)
        env = dict(self.env, LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")
        plan = self.plan(env=env)
        self.assertIn(self.a.split("#")[0], plan["sources"])
        self.analyze(plan)
        self.stage()
        self.publish(env=env, contains="Published review-b:")
        self.assertEqual(self.git("rev-parse", "HEAD^").strip(), first)
        self.assertIn(self.a, self.git("show", f"HEAD:{TOPIC}"))

    def test_extracted_gap_must_keep_resolution_and_question(self):
        original = self.load(f"{self.records}/resolution.json")
        self.save(f"{self.records}/resolution.json", {"summary": "Search", "gaps": []})
        self.plan(expected=1, contains="no Resolver outcome")
        original["gaps"][0]["question"] = "What applies at room temperature?"
        self.save(f"{self.records}/resolution.json", original)
        self.plan(expected=1, contains="keep the question")

    def test_conflict_needs_distinct_evidence_and_visible_issue(self):
        path = f"{self.records}/resolution.json"
        resolution = self.load(path)
        gap = resolution["gaps"][0]
        gap["status"] = "conflict"
        gap["evidence"] = [self.a, self.a]
        self.save(path, resolution)
        self.plan(expected=1, contains="finish with sourced resolution")
        gap["evidence"] = [self.a, self.report]
        self.save(path, resolution)
        self.write("issues.md", "# Hidden conflict\n")
        self.plan(expected=1, contains="record the conflict in issues.md")

    def test_publish_rejects_missing_and_stale_review(self):
        self.stage()
        self.publish(expected=1, contains="analysis.json")
        previous = self.analyze()
        previous["pages"][TOPIC]["claims"].pop("4")
        self.save(f"{self.records}/analysis.json", previous)
        self.publish(expected=1, contains="incomplete claims coverage")
        self.analyze()
        original = (self.vault / "issues.md").read_text(encoding="utf-8")
        self.write("issues.md", original + "\nNew, unreviewed details.\n")
        self.stage()
        self.publish(expected=1, contains="stale or missing issues_sha256")
        self.git("rev-parse", "--verify", "HEAD", expected=128)

    def test_publish_rejects_index_divergence_even_if_git_status_hides_it(self):
        self.analyze()
        correct = (self.vault / TOPIC).read_text(encoding="utf-8")
        self.write(TOPIC, correct.replace("0.60-0.90", "0.65-0.90"))
        self.stage()
        self.git("update-index", "--assume-unchanged", TOPIC)
        self.write(TOPIC, correct)
        self.assertIn("A  " + TOPIC, self.git("status", "--porcelain"))
        self.publish(expected=1, contains=f"staged contents differ from the reviewed file: {TOPIC}")
        self.git("update-index", "--no-assume-unchanged", TOPIC)
        self.stage()
        self.publish(contains="Published review-a:")

    def test_unrelated_staging_is_preserved_and_blocks_publish(self):
        self.analyze()
        self.stage()
        self.write("unrelated.md", "Local draft\n")
        self.git("add", "--", "unrelated.md")
        self.publish(expected=1, contains="remove unrelated staged file")
        self.assertIn("unrelated.md", self.git("diff", "--cached", "--name-only"))

    def test_ref_write_failure_can_be_retried_without_partial_commit(self):
        self.analyze()
        self.stage()
        branch = self.git("symbolic-ref", "HEAD").strip()
        lock = self.vault / ".git" / (branch + ".lock")
        lock.parent.mkdir(parents=True, exist_ok=True)
        lock.touch()
        self.publish(expected=1)
        self.git("rev-parse", "--verify", "HEAD", expected=128)
        lock.unlink()
        self.publish(contains="Published review-a:")
        self.assertEqual(self.git("rev-list", "--count", "HEAD").strip(), "1")

    def test_published_note_is_additive_and_source_cannot_disappear(self):
        self.initial_publication()
        self.build = "review-b"
        self.ledger(self.a)
        note = self.a.split("#")[0]
        original = (self.vault / note).read_text(encoding="utf-8")
        self.write(note, original.replace("line 3", "line 4"))
        self.plan(expected=1, contains="preserve published evidence")
        self.write(note, original + "\n### ev-extra\n\n- Locator: line 3\n- Excerpt: Approved operating value.\n")
        self.assertIn("ev-extra", self.plan()["sources"][note]["anchors"])
        self.write(note, original)
        manifest = self.load("manifest.json")
        del manifest["sources"]["spec"]
        self.save("manifest.json", manifest)
        (self.vault / note).unlink()
        self.write(TOPIC, f"# Test\n\n- [事实] The test recorded mounting clearance. [Test](../{self.report})\n")
        self.write("index.md", f"# Wiki\n\n- [Test]({self.report.split('#')[0]})\n- [Topic]({TOPIC})\n")
        self.save(f"{self.records}/extraction.json", {"gaps": []})
        self.save(f"{self.records}/resolution.json", {"summary": "No new gaps", "gaps": []})
        self.plan(expected=1, contains="retain every published original")

    def test_publish_accepts_git_crlf_normalization(self):
        self.git("config", "core.autocrlf", "true")
        self.analyze()
        page = self.vault / TOPIC
        text = page.read_text(encoding="utf-8")
        page.write_bytes(text.replace("\n", "\r\n").encode("utf-8"))
        self.analyze()
        self.stage()
        self.publish(contains="Published review-a:")


if __name__ == "__main__":
    unittest.main()
