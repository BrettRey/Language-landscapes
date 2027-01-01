#!/usr/bin/env python3
"""Stage the October 2026 publication payload LOCALLY (no upload, no push, no website-repo edit).

Writes supplements/audio/publication-staging-2026-10/ with
  release/chapter-NN/            the exact media files each GitHub release would carry (symlinks) + payload.json (size, sha256)
  site/language-landscapes/...   the website files that would change: audio/chapter-NN/{index.html,reference,txt,m3u},
                                 errata/index.html (+ its folder), and index.html with six new list items
  PAYLOAD.md                     the enumerated list with sizes
"""
import hashlib, html, json, os, re, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parents[2]; AUDIO = ROOT / 'supplements/audio'
SITE = ROOT.parents[1] / 'personal/personal-website/language-landscapes'
OUT = AUDIO / 'publication-staging-2026-10'
CHAPTERS = ['07', '08', '10', '11', '16', '17']
BLURB = {
 '07': 'Speech and the sound system. Listen with a transcript and {n} navigable sections, spoken explanations of the figures and charts, and a written reference with the symbols and transcriptions. Includes the Chapter 7 corrections. AI narration using Brett\'s approved voice.',
 '08': 'Analysing vocabulary. Listen with a transcript and {n} navigable sections, the word-family tree and frequency figures explained aloud, and a written reference with the tables. Includes the Chapter 8 corrections. AI narration using Brett\'s approved voice.',
 '10': 'Questions and interrogatives. Listen with a transcript and {n} navigable sections, exercises, and the tables and trees explained aloud, with a written reference. Includes the Chapter 10 corrections. AI narration using Brett\'s approved voice.',
 '11': 'Negation. Listen with a transcript and {n} navigable sections, the Old English and cross-language examples, and the trees explained aloud, with a written reference. Includes the Chapter 11 corrections. AI narration using Brett\'s approved voice, including the French, Japanese and Czech phrases.',
 '16': 'Pragmatics. Listen with a transcript and {n} navigable sections, the example tables explained aloud, and a written reference. Includes the Chapter 16 corrections. AI narration using Brett\'s approved voice, including the Indonesian phrase.',
 '17': 'Conversations. Listen with a transcript and {n} navigable sections, the transcripts and margin notes explained aloud, and a written reference. Includes the Chapter 17 corrections. AI narration using Brett\'s approved voice.',
}
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
if OUT.exists(): shutil.rmtree(OUT)
(OUT / 'release').mkdir(parents=True); site = OUT / 'site/language-landscapes'; shutil.copytree(SITE / 'errata', site / 'errata')
# errata page: the approved preview
shutil.copy(AUDIO / 'errata-preview-2026-10/index.html', site / 'errata/index.html')
lines = ['# Publication payload, staged locally 2026-10-29', '', 'Nothing here is uploaded or pushed. Release repo: BrettRey/brettreynolds.github.io (one GitHub release per chapter, as for Chapter 5). Website files below go under personal/personal-website/language-landscapes/.', '']
total = 0; counts = {}
for c in CHAPTERS:
    base = AUDIO / f'chapter-{c}-2026-10'; fin = base / 'final'; idx = json.loads((fin / 'track-index.json').read_text())
    tag = f'language-landscapes-chapter-{c}-audio-2026-10'
    subprocess.run([sys.executable, str(ROOT / 'scripts/voice/chapter_build_page.py'), '--chapter', c, '--output-dir', str(OUT / f'_build-{c}')], check=True, capture_output=True)
    d = site / f'audio/chapter-{c}'; d.mkdir(parents=True)
    b = OUT / f'_build-{c}'
    shutil.copy(b / f'chapter-{c}-transcript.html', d / 'index.html')
    for n in (f'chapter-{c}-reference.html', f'chapter-{c}-transcript.txt', f'chapter-{c}.m3u'): shutil.copy(b / n, d / n)
    shutil.rmtree(b)
    rel = OUT / 'release' / f'chapter-{c}'; rel.mkdir()
    media = [fin / t['mp3'] for t in idx['tracks']] + [fin / f'chapter-{c}.mp3', fin / f'chapter-{c}.m4b']
    payload = []
    for m in media:
        os.symlink(m, rel / m.name); payload.append(dict(name=m.name, bytes=m.stat().st_size, sha256=sha(m)))
    (rel / 'payload.json').write_text(json.dumps(dict(tag=tag, repo='BrettRey/brettreynolds.github.io', assets=payload), indent=1) + '\n')
    size = sum(p['bytes'] for p in payload); total += size; counts[c] = len(payload)
    lines += [f'## Chapter {int(c)}: {idx["title"]} ({idx["total_hhmmss"]})', f'- GitHub release `{tag}`: {len(payload)} media files, {size / 1e6:.0f} MB ({len(idx["tracks"])} section MP3s, chapter-{c}.mp3, chapter-{c}.m4b)',
              f'- Website: `audio/chapter-{c}/index.html`, `chapter-{c}-reference.html`, `chapter-{c}-transcript.txt`, `chapter-{c}.m3u`', '']
# landing page
landing = (SITE / 'index.html').read_text()
anchor = '      <li>\n        <span class="resource-name"><a href="tree-builder/">'
assert landing.count(anchor) == 1
items = ''
for c in CHAPTERS:
    idx = json.loads((AUDIO / f'chapter-{c}-2026-10/final/track-index.json').read_text())
    items += f'      <li>\n        <span class="resource-name"><a href="audio/chapter-{c}/">Chapter {int(c)} audio companion</a></span>\n        <span class="status">live</span><br>\n        {html.escape(BLURB[c].format(n=len(idx["tracks"])), quote=False)}\n      </li>\n'
(site / 'index.html').write_text(landing.replace(anchor, items + anchor))
lines += ['## Errata page and landing page', f'- `errata/index.html`: {len(__import__("errata_entries_2026_10").ENTRIES)} new entries added (the approved preview, plus the Gilman entry); the rest of the errata folder is unchanged.', '- `index.html` (book landing page): six new audio-companion list items before "Build a syntax tree".', '',
          f'## Totals', f'- {sum(counts.values())} media files in six GitHub releases, {total / 1e6:.0f} MB.', f'- Website files: {sum(1 for _ in (site / "audio").rglob("*") if _.is_file())} new under audio/, plus the two changed pages.', '']
(OUT / 'PAYLOAD.md').write_text('\n'.join(lines))
print('\n'.join(lines))
