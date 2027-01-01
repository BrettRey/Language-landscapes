#!/usr/bin/env python3
"""Build a LOCAL preview of the errata page with the October 2026 entries added. Touches nothing in the website repo.

Output: supplements/audio/errata-preview-2026-10/ (a copy of the site's errata folder with the new rows inserted in page order),
plus source-verification.json (published PDF md5, entries, review references). Run chapter_check_errata.py to check it.
"""
import hashlib, json, re, shutil, sys
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import errata_entries_2026_10 as E
ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT.parents[1] / 'personal/personal-website/language-landscapes/errata'
OUT = ROOT / 'supplements/audio/errata-preview-2026-10'
PDF = ROOT / 'supplements/audio/chapter-04-2026-10/qa/errata/published.pdf'
assert hashlib.md5(PDF.read_bytes()).hexdigest() == '0bb3df22b15868a95f04a51b6bc192de'
if OUT.exists(): shutil.rmtree(OUT)
shutil.copytree(SITE, OUT)
page = (OUT / 'index.html').read_text()
new = [e for e in E.ENTRIES if f'id="{e[0]}"' not in page]
assert len(new) in (0, len(E.ENTRIES)) or all(f'id="{e[0]}"' in page for e in E.ENTRIES if e not in new), 'partly applied'
first = lambda pages: int(re.match(r'\d+', pages)[0]) if re.match(r'\d', pages) else 0  # roman-numeral front matter sorts first
row = lambda i, pages, html: f'        <tr id="{i}">\n          <td>{pages}</td>\n          <td>\n            {html}\n          </td>\n        </tr>\n'
for i, pages, ch, ref, html in sorted(new, key=lambda e: first(e[1])):
    starts = [(m.start(), int(re.match(r'\d+', m.group(1))[0])) for m in re.finditer(r'        <tr[^>]*>\n          <td>([^<]*)</td>', page)]
    pos = next((st for st, pg in starts if pg > first(pages)), page.index('      </tbody>'))
    page = page[:pos] + row(i, pages, html) + page[pos:]
(OUT / 'index.html').write_text(page)
(OUT / 'source-verification.json').write_text(json.dumps(dict(
    built_at=datetime.now(timezone.utc).isoformat(), source_file=str(PDF.relative_to(ROOT)), md5='0bb3df22b15868a95f04a51b6bc192de',
    page_mapping='printed page = PDF page minus 22; folio read on each page', approval='Brett, in chat, 2026-10-29: "all approved" on supplements/audio/errata-review-2026-10-29.md',
    entries=[dict(id=i, printed_pages=p, chapter=c, review_reference=r) for i, p, c, r, h in E.ENTRIES], held=E.HELD, status='local preview; nothing published'), indent=2, ensure_ascii=False) + '\n')
print(f'Preview with {len(E.ENTRIES)} new entries: {OUT}/index.html')
