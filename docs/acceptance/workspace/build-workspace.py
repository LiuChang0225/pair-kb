from pathlib import Path
p = Path(__file__).resolve().parent
base = (p.parent / 'wiki-graph' / 'index.html').read_text(encoding='utf-8')
extension = (p / 'workspace-extension.js').read_text(encoding='utf-8')
assert '</script></body></html>' in base
output = base.replace('PAIR Knowledge · Wiki & Graph 验收样板', 'PAIR Knowledge · 全知识库验收样板', 1).replace('</script></body></html>', '</script>\n<script>\n' + extension + '\n</script></body></html>', 1)
(p / 'index.html').write_bytes(output.encode('utf-8'))

# v1.1: deterministic navigation overlay against the v1.0 build.
import json
patch = json.loads((p / 'navigation-v11.patch.json').read_text(encoding='utf-8'))
old = (p / 'index.html').read_text(encoding='utf-8').rstrip()
assert old == patch['prefix'] + patch['old'] + patch['suffix'], 'v1.0 base mismatch'
(p / 'index.html').write_bytes((patch['prefix'] + patch['new'] + patch['suffix']).encode('utf-8'))
