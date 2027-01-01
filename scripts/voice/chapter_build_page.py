#!/usr/bin/env python3
"""Build a chapter's audio/transcript page, written-reference page, text transcript and playlist locally.

    chapter_build_page.py --chapter 07 --local-media          # preview next to the audio in final/
    chapter_build_page.py --chapter 07 --output-dir DIR       # release-URL variant (media on the GitHub release)

Modelled on chapter-05-2026-10/production/build-page.py. Nothing is uploaded or published.
"""
import argparse, html, json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chapter_reference
import errata_entries_2026_10 as errata

AUDIO = Path(__file__).resolve().parents[2] / 'supplements/audio'
CSS = '''body{max-width:72ch;margin:3rem auto;padding:0 1.2rem;font:18px/1.65 Georgia,serif;color:#17252a;background:#fffdf8}h1,h2,h3,nav,audio{font-family:system-ui,sans-serif}h1{font-size:2rem;line-height:1.2}h2{margin-top:3rem;font-size:1.3rem}h3{font-size:1.1rem}a{color:#176164}nav{font-size:.9rem}audio{width:100%}.tools{font:14px/1.5 system-ui,sans-serif}.table-wrap{overflow-x:auto;margin:1.5rem 0}table{border-collapse:collapse;width:100%;font-size:.83rem}th,td{border:1px solid #bbb;padding:.4rem;text-align:left;vertical-align:top}th{background:#eef3f0}blockquote{border-left:3px solid #b0c2bd;margin-left:0;padding-left:1rem}button{font:inherit;cursor:pointer}section{scroll-margin-top:1rem}code{overflow-wrap:anywhere;white-space:pre-wrap}p,li{overflow-wrap:anywhere}'''
# Language material voiced separately and spliced in (chapter -> sentence for the page credit).
SPLICE_NOTE = {
    '11': 'The French, Japanese and Czech phrases were generated separately in the same voice and spliced into the narration.',
    '16': 'The Indonesian phrase was generated separately in the same voice and spliced into the narration.',
}

def clock(s):
    s = round(s); return f'{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}'

def paras(s):
    return '\n'.join('<p>' + html.escape(p.strip()) + '</p>' for p in s.split('\n\n') if p.strip())

def shell(title):
    return ['<!doctype html>', '<html lang="en"><head><meta charset="utf-8">', '<meta name="viewport" content="width=device-width,initial-scale=1">',
            f'<title>{html.escape(title)}</title>', f'<style>{CSS}</style></head><body>']

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chapter', required=True)
    ap.add_argument('--output-dir', type=Path)
    ap.add_argument('--local-media', action='store_true')
    ap.add_argument('--release-tag')
    a = ap.parse_args()
    n = a.chapter; num = int(n)
    root = AUDIO / f'chapter-{n}-2026-10'
    out = a.output_dir or root / 'final'
    out.mkdir(parents=True, exist_ok=True)
    idx = json.loads((root / 'final/track-index.json').read_text())
    tracks = idx['tracks']; by_id = {t['id']: t for t in tracks}
    title = idx['title']
    tag = a.release_tag or f'language-landscapes-chapter-{n}-audio-2026-10'
    base = '.' if a.local_media else f'https://github.com/BrettRey/brettreynolds.github.io/releases/download/{tag}'
    credit = 'AI narration using the author’s approved voice'
    splice = SPLICE_NOTE.get(n, '')
    mine = sorted([e for e in errata.ENTRIES if e[2] == n], key=lambda e: int(e[1].split('–')[0].split(',')[0]))
    errata_note = f'The narration incorporates the <a href="../../errata/#{mine[0][0]}">corrections to this chapter</a> listed on the errata page.' if mine else ''
    page = shell(f'Language Landscapes – Chapter {num} audio and transcript')
    page += ['<p class="tools"><a href="../../">Language Landscapes</a> · <a href="https://brettrey.github.io/TESL5002/">TESL 5002</a></p>',
             f'<h1>Chapter {num}</h1>', f'<p>{html.escape(title)}</p>',
             f'<p class="tools">Brett Reynolds · Adapted narrated companion · {credit}</p>',
             f'<p class="tools">{clock(idx["total_seconds"])} · {len(tracks)} sections</p>',
             f'<p>The narration is adapted from the chapter for listening: tables, diagrams and transcriptions are described aloud, and the exercises have pause points. {html.escape(splice)} {errata_note} The <a href="chapter-{n}-reference.html">written reference</a> gives the tables, transcriptions, diagram guides and sources.</p>',
             f'<audio id="chapter-audio" controls preload="none" src="{base}/chapter-{n}.mp3"></audio>',
             f'<p class="tools" id="audio-feedback">To report unnatural pronunciation or delivery, <a href="mailto:brett.reynolds@humber.ca?subject=Language%20Landscapes%20audio%3A%20Chapter%20{num}&amp;body=Chapter%3A%20{num}%0ATimestamp%3A%0ASection%20title%20%28if%20listening%20to%20a%20section%20download%29%3A%0ADescription%3A%0A">email Brett</a> with the timestamp and a brief description. Please include the chapter number and, for a section download, the section title.</p>',
             f'<p class="tools"><a href="{base}/chapter-{n}.m4b">Audiobook with {len(tracks)} chapter markers</a> · <a href="{base}/chapter-{n}.mp3">Complete MP3</a> · <a href="chapter-{n}.m3u">Track playlist</a> · <a href="chapter-{n}-transcript.txt">Text transcript</a> · <a href="chapter-{n}-reference.html">Written reference</a></p>',
             '<h2>Sections</h2><nav aria-label="Audio sections"><ol>']
    for t in tracks:
        page.append(f'<li><a href="#section-{t["number"]}">{html.escape(t["title"])}</a> <span class="tools">{clock(t["start_seconds"])}</span></li>')
    page.append('</ol></nav>')
    for t in tracks:
        url = t['mp3'] if a.local_media else t.get('public_mp3_url') or base + '/' + Path(t['mp3']).name
        page += [f'<section id="section-{t["number"]}"><h2>{t["number"]:02d}. {html.escape(t["title"])}</h2>',
                 f'<p class="tools"><button type="button" data-seek="{t["start_seconds"]:.5f}">Play from {clock(t["start_seconds"])}</button> · <a href="{url}">Section MP3</a></p>',
                 paras(t['text']), '</section>']
    page += ['<script>const a=document.getElementById("chapter-audio");document.querySelectorAll("[data-seek]").forEach(b=>b.addEventListener("click",()=>{a.currentTime=parseFloat(b.dataset.seek);a.play();}));</script>', '</body></html>']
    (out / f'chapter-{n}-transcript.html').write_text('\n'.join(page) + '\n')

    ref = chapter_reference.clean(n)
    (root / 'production/reference.md').write_text(ref)
    ref = re.sub(r'\b[A-Z][0-9]{2}\b', lambda m: f'[section {by_id[m[0]]["number"]}](./#section-{by_id[m[0]]["number"]})' if m[0] in by_id else m[0], ref)
    ref = re.sub(r'^### ', '## ', ref, flags=re.M)
    conv = subprocess.run(['pandoc', '--from=gfm', '--to=html5'], input=ref, text=True, capture_output=True, check=True).stdout
    conv = conv.replace('<table>', '<div class="table-wrap" tabindex="0" role="region" aria-label="Reference table"><table>').replace('</table>', '</table></div>')
    conv = re.sub(r'<th(\s[^>]*)?>', lambda m: '<th scope="col"' + (m[1] or '') + '>', conv)
    refs = shell(f'Language Landscapes – Chapter {num} written reference') + [
        f'<p class="tools"><a href="./">Chapter {num} audio</a> · <a href="../../">Language Landscapes</a></p>',
        f'<h1>Chapter {num}: written reference</h1>', f'<p>{html.escape(title)}: tables, transcriptions, diagram guides and sources for the narration.</p>', conv, '</body></html>']
    (out / f'chapter-{n}-reference.html').write_text('\n'.join(refs) + '\n')
    (out / f'chapter-{n}-transcript.txt').write_text((root / f'final/chapter-{n}-transcript.txt').read_text())
    (out / f'chapter-{n}.m3u').write_text('#EXTM3U\n' + ''.join(
        f'#EXTINF:{round(t["duration_seconds"])},{t["number"]:02d}. {t["title"]}\n' + (t['mp3'] if a.local_media else t.get('public_mp3_url') or base + '/' + Path(t['mp3']).name) + '\n' for t in tracks))
    print(f'Chapter {n}: built transcript page, reference page, playlist for {len(tracks)} sections in {out}')

if __name__ == '__main__':
    main()
