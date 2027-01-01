#!/usr/bin/env python3
"""Build the Preface audio page and stage its publication payload LOCALLY (no upload, no push, no website-repo edit).

Writes supplements/audio/preface-2026-10/staging/{release,site}/ and PAYLOAD.md. Modelled on chapter_build_page.py and chapter_publication_stage.py.
  --local-media   also write a preview page that plays the local tracks (final/preface-preview.html)
"""
import argparse, hashlib, html, json, os, re, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chapter_build_page as bp
ROOT = Path(__file__).resolve().parents[2]; R = ROOT / 'supplements/audio/preface-2026-10'; FIN = R / 'final'
SITE = ROOT.parents[1] / 'personal/personal-website/language-landscapes'
TAG = 'language-landscapes-preface-audio-2026-10-r2'; REL = f'https://github.com/BrettRey/brettreynolds.github.io/releases/download/{TAG}'
ap = argparse.ArgumentParser(); ap.add_argument('--local-media', action='store_true'); a = ap.parse_args()
idx = json.loads((FIN / 'track-index.json').read_text()); tracks = idx['tracks']; clock = bp.clock
def page(base, local):
    t = bp.shell('Language Landscapes – Preface audio and transcript')
    t += ['<p class="tools"><a href="../../">Language Landscapes</a> · <a href="https://brettrey.github.io/TESL5002/">TESL 5002</a></p>', '<h1>Preface</h1>', '<p>Language Landscapes: The ESL teacher’s guide to how English works</p>',
          f'<p class="tools">Brett Reynolds · Adapted narrated companion · {bp.html.escape("AI narration using the author’s approved voice")}</p>', f'<p class="tools">{clock(idx["total_seconds"])} · {len(tracks)} sections</p>',
          '<p>The narration is adapted from the Preface for listening: the footnote with web addresses is left out, citations are spoken by author and title, the vowel example for Canadian raising is described in words, and TESL, ESL, EFL and CGEL are spelled out at first mention. It reads &ldquo;lexical categories&rdquo; where the printed text says &ldquo;lexical classes&rdquo;; see the <a href="../../errata/#pxiv-lexical-classes">errata page</a>.</p>',
          f'<audio id="chapter-audio" controls preload="none" src="{base}/preface.mp3"></audio>',
          '<p class="tools" id="audio-feedback">To report unnatural pronunciation or delivery, <a href="mailto:brett.reynolds@humber.ca?subject=Language%20Landscapes%20audio%3A%20Preface&amp;body=Chapter%3A%20Preface%0ATimestamp%3A%0ASection%20title%20%28if%20listening%20to%20a%20section%20download%29%3A%0ADescription%3A%0A">email Brett</a> with the timestamp and a brief description. Please include, for a section download, the section title.</p>',
          f'<p class="tools"><a href="{base}/preface.m4b">Audiobook with {len(tracks)} chapter markers</a> · <a href="{base}/preface.mp3">Complete MP3</a> · <a href="preface.m3u">Track playlist</a> · <a href="preface-transcript.txt">Text transcript</a></p>', '<h2>Sections</h2><nav aria-label="Audio sections"><ol>']
    t += [f'<li><a href="#section-{e["number"]}">{html.escape(e["title"])}</a> <span class="tools">{clock(e["start_seconds"])}</span></li>' for e in tracks] + ['</ol></nav>']
    for e in tracks:
        url = e['mp3'] if local else f'{base}/{Path(e["mp3"]).name}'
        t += [f'<section id="section-{e["number"]}"><h2>{e["number"]:02d}. {html.escape(e["title"])}</h2>', f'<p class="tools"><button type="button" data-seek="{e["start_seconds"]:.5f}">Play from {clock(e["start_seconds"])}</button> · <a href="{url}">Section MP3</a></p>', bp.paras(e['text']), '</section>']
    t += ['<script>const a=document.getElementById("chapter-audio");document.querySelectorAll("[data-seek]").forEach(b=>b.addEventListener("click",()=>{a.currentTime=parseFloat(b.dataset.seek);a.play();}));</script>', '</body></html>']
    return '\n'.join(t) + '\n'
if a.local_media:
    (FIN / 'preface-preview.html').write_text(page('.', True)); print('preview:', FIN / 'preface-preview.html'); sys.exit()
ST = R / 'staging'
if ST.exists(): shutil.rmtree(ST)
d = ST / 'site/language-landscapes/audio/preface'; d.mkdir(parents=True); (ST / 'release').mkdir()
(d / 'index.html').write_text(page(REL, False)); shutil.copy(FIN / 'preface-transcript.txt', d / 'preface-transcript.txt')
(d / 'preface.m3u').write_text('#EXTM3U\n' + ''.join(f'#EXTINF:{round(e["duration_seconds"])},{e["number"]:02d}. {e["title"]}\n{REL}/{Path(e["mp3"]).name}\n' for e in tracks))
media = [FIN / e['mp3'] for e in tracks] + [FIN / 'preface.mp3', FIN / 'preface.m4b']; pay = []
for m in media:
    os.symlink(m, ST / 'release' / m.name); h = hashlib.sha256()
    with open(m, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    pay.append(dict(name=m.name, bytes=m.stat().st_size, sha256=h.hexdigest()))
(ST / 'release/payload.json').write_text(json.dumps(dict(tag=TAG, repo='BrettRey/brettreynolds.github.io', assets=pay), indent=1) + '\n')
landing = (SITE / 'index.html').read_text(); landing_done = 'audio/preface/' in landing; anchor = '      <li>\n        <span class="resource-name"><a href="audio/chapter-01/">'
assert landing_done or landing.count(anchor) == 1
item = f'      <li>\n        <span class="resource-name"><a href="audio/preface/">Preface audio companion</a></span>\n        <span class="status">live</span><br>\n        Listen to the Preface with a transcript and {len(tracks)} navigable sections, or download it for offline listening. AI narration using Brett\'s approved voice.\n      </li>\n'
if not landing_done: (ST / 'site/language-landscapes/index.html').write_text(landing.replace(anchor, item + anchor))
size = sum(p['bytes'] for p in pay)
(ST / 'PAYLOAD.md').write_text(f'''# Preface publication payload, staged locally 2026-10-29

Nothing uploaded or pushed.
- GitHub release `{TAG}` on BrettRey/brettreynolds.github.io: {len(pay)} media files, {size / 1e6:.0f} MB ({len(tracks)} section MP3s, preface.mp3, preface.m4b).
- Website (under personal/personal-website/language-landscapes/): `audio/preface/index.html`, `audio/preface/preface-transcript.txt`, `audio/preface/preface.m3u` (new); the landing page is unchanged when the Preface item is already live.
''')
print((ST / 'PAYLOAD.md').read_text())
