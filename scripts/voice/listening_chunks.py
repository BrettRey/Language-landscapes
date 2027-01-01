#!/usr/bin/env python3
"""Cut the passages Brett should listen to out of the raw takes, using ElevenLabs character alignment.

Writes numbered chunk mp3s, one combined listening-check.mp3 (1.5 s of silence between chunks) and index.md
with a timestamp per chunk, into supplements/audio/listening-check-2026-10/. No synthesis calls.
"""
import json, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2] / 'supplements/audio'
OUT = ROOT / 'listening-check-2026-10'
# (chapter, take id, start phrase, end phrase, why listen). start/end None = whole take. End phrase is included.
SPECS = [
 ('10', 'N01', 'In most dialects', 'the last alternative, “seven thirty”', 'v4: intonation described, not demonstrated'),
 ('10', 'C01', 'declarative clauses with rising intonation', 'Do we have a test?”', 'v4: “We have a test?” vs “Do we have a test?”'),
 ('10', 'C02', 'Person A says, with rising intonation', 'do you want to come?', 'v4: rising “You’re going?”'),
 ('10', 'P06', 'Basic interrogatives with do-support', 'Do you like pizza?', 'does “do” sound like “do” (ASR heard “due”)?'),
 ('10', 'B02', 'A footnote adds', 'ninety-nine.', '“Lass” (ASR heard “loss”)'),
 ('10', 'F02', 'The table of lexical', 'sea gel.', 'CGEL as “sea gel”'),
 ('08', 'D02', 'Verb-forming', 'and “ify”.', 'affix names: ize, en, ate, ify'),
 ('08', 'D03', 'Noun-forming', 'and “ery”.', 'affix names: tion, ism, ity ...'),
 ('11', 'J07', 'On this stylized account', 'hosting the negator.', 'v4: emphatic “do come and see us, darling”'),
 ('11', 'J05', 'Stage three.', 'which dates', 'how “ne” is pronounced (ASR heard “knee”, “na”)'),
 ('11', 'J10', 'Stage one is the Old English', 'spelled E-N.', 'how “ne” is pronounced; “dunno”'),
 ('11', 'Q01', 'One. Can you explain', 'disappearance?', 'how “ne” is pronounced'),
 ('11', 'FR101', None, None, 'French splice material'),
 ('11', 'CS101', None, None, 'Czech splice material'),
 ('11', 'JA101', None, None, 'Japanese splice material'),
 ('11', 'JA201', None, None, 'Japanese splice material (はい examples)'),
 ('16', 'C07', 'Here are three cases', 'not relevant', 'v4: ironic breaches'),
 ('16', 'S05', 'Consider the contrast', 'I see”.', 'v4: “I know” vs “I see”'),
 ('16', 'ID01', None, None, 'Indonesian splice material (“Sudah mandi”)'),
 ('17', 'K06', 'Other times', 'self-deprecating humour.', 'v4: rising “Defen...?”'),
 ('17', 'W04', 'The teacher says', 'incomplete “Pa”', 'v4: “Pa...” / “Par...”'),
 ('17', 'C05', 'Consider how Korean', 'as Maynard describes.', 'v4: “hai” and the long “eh”'),
]

def run(*a):
    return subprocess.run(a, capture_output=True, text=True, check=True)

def span(ch, ident, start, end):
    base = ROOT / f'chapter-{ch}-2026-10'
    audio = base / f'raw/{ident}-take-01.mp3'
    al = json.loads((base / f'raw/{ident}-take-01-alignment.json').read_text())['alignment']
    dur = float(run('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(audio)).stdout)
    if start is None:
        return audio, 0.0, dur
    text = ''.join(al['characters'])
    i = text.find(start); assert i >= 0, (ch, ident, start)
    j = text.find(end, i); assert j >= 0, (ch, ident, end)
    j += len(end) - 1
    t0 = max(0.0, al['character_start_times_seconds'][i] - 0.3)
    t1 = min(dur, al['character_end_times_seconds'][j] + 0.6)
    return audio, t0, t1

def main():
    OUT.mkdir(exist_ok=True)
    silence = OUT / '_silence.mp3'
    run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-t', '1.5', '-b:a', '192k', str(silence))
    lines, listing, clock = ['# Listening check', '', 'Play `listening-check.mp3`; each chunk starts at the time shown. Cut from the raw first takes, not edited.', '', '| # | Time | Chapter | Section | Listen for |', '|---|---|---|---|---|'], [], 0.0
    for n, (ch, ident, s, e, why) in enumerate(SPECS, 1):
        audio, t0, t1 = span(ch, ident, s, e)
        chunk = OUT / f'{n:02d}-ch{ch}-{ident}.mp3'
        run('ffmpeg', '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-to', f'{t1:.3f}', '-i', str(audio), '-ar', '44100', '-ac', '1', '-b:a', '192k', str(chunk))
        d = t1 - t0
        lines.append(f'| {n} | {int(clock // 60)}:{int(clock % 60):02d} | {int(ch)} | {ident} | {why} |')
        listing += [f"file '{chunk}'", f"file '{silence}'"]
        clock += d + 1.5
    (OUT / '_list.txt').write_text('\n'.join(listing) + '\n')
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(OUT / '_list.txt'), '-c', 'copy', str(OUT / 'listening-check.mp3'))
    (OUT / 'index.md').write_text('\n'.join(lines) + f'\n\nTotal {int(clock // 60)}:{int(clock % 60):02d}.\n')
    print('\n'.join(lines)); print('total', round(clock))

if __name__ == '__main__':
    main()
