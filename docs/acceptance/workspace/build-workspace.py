from pathlib import Path
p = Path(__file__).resolve().parent
base = (p.parent / 'wiki-graph' / 'index.html').read_text(encoding='utf-8')
extension = (p / 'workspace-extension.js').read_text(encoding='utf-8')
assert '</script></body></html>' in base
output = base.replace('PAIR Knowledge · Wiki & Graph 验收样板', 'PAIR Knowledge · 全知识库验收样板', 1).replace('</script></body></html>', '</script>\n<script>\n' + extension + '\n</script></body></html>', 1)
(p / 'index.html').write_bytes(output.encode('utf-8'))
