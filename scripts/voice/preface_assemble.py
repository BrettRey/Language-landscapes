#!/usr/bin/env python3
"""Assemble the Preface audio locally: latest take per section, per-track loudness -24.5 LUFS / peak <= -1.6 dBTP, 0.6 s gaps (0.5 s tail),
MP3 and M4B (with chapter marks), per-section tracks, transcript, track-index.json. No synthesis calls."""
import json, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chapter_assemble as ca
R = Path(__file__).resolve().parents[2] / 'supplements/audio/preface-2026-10'; OUT = R / 'final'
for d in ('tracks', 'wav'): (OUT / d).mkdir(parents=True, exist_ok=True)
secs = json.loads((R / 'sections.json').read_text()); RATE = ca.RATE
def latest(i):
    e = R / 'edited' / f'{i}-edit-01.mp3'  # a locally spliced version wins over the raw takes
    return e if e.exists() else sorted((R / 'raw').glob(f'{i}-take-0?.mp3'))[-1]
parts, entries, cursor = [], [], 0
for n, s in enumerate(secs, 1):
    src = latest(s['id']); a = ca.silence_trim(ca.samples(src)).astype(np.float32)
    ramp = round(.005 * RATE)
    if np.sqrt(np.mean(a[:ramp] ** 2)) < .0032: a[:ramp] *= np.linspace(0, 1, ramp)
    if np.sqrt(np.mean(a[-ramp:] ** 2)) < .0032: a[-ramp:] *= np.linspace(1, 0, ramp)
    probe = OUT / 'wav' / '_probe.wav'; ca.write_wav(probe, a); before = ca.levels(probe)
    gain = min(ca.TARGET - before['input_i'], ca.PEAK - before['input_tp']); a *= 10 ** (gain / 20)
    wp, mp = OUT / 'wav' / f"{n:02d}-{s['id']}.wav", OUT / 'tracks' / f"{n:02d}-{s['id']}.mp3"
    ca.write_wav(wp, a); m = ca.levels(wp); assert m['input_tp'] <= -1.49, (s['id'], m)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(wp), '-c:a', 'libmp3lame', '-b:a', '192k', '-metadata', f"title={s['title']}", '-metadata', 'artist=Brett Reynolds',
                    '-metadata', 'album=Language Landscapes: Preface', '-metadata', f'track={n}/{len(secs)}', str(mp)], check=True)
    gap = .5 if n == len(secs) else .6
    entries.append(dict(number=n, id=s['id'], title=s['title'], start_seconds=cursor / RATE, duration_seconds=len(a) / RATE, following_silence_seconds=gap, text=s['written'],
                        mp3=str(mp.relative_to(OUT)), source=str(src.relative_to(R)), take=(int(src.stem[-2:]) if src.parent.name == 'raw' else 'edited'), loudness=m, gain_db=round(float(gain), 2)))
    parts += [a, np.zeros(round(gap * RATE), dtype=np.float32)]; cursor += len(a) + round(gap * RATE)
    print(f"{n:02d} {s['id']}: {len(a) / RATE:.1f}s, take {entries[-1]['take']}, {m['input_i']:.2f} LUFS", flush=True)
(OUT / 'wav' / '_probe.wav').unlink(missing_ok=True)
master = np.concatenate(parts); ca.write_wav(OUT / 'preface.wav', master)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(OUT / 'preface.wav'), '-c:a', 'libmp3lame', '-b:a', '192k', '-metadata', 'title=Preface', '-metadata', 'artist=Brett Reynolds', '-metadata', 'album=Language Landscapes', str(OUT / 'preface.mp3')], check=True)
meta = ';FFMETADATA1\ntitle=Language Landscapes: Preface\nartist=Brett Reynolds\n' + ''.join(f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(e['start_seconds'] * 1000)}\nEND={round((e['start_seconds'] + e['duration_seconds'] + e['following_silence_seconds']) * 1000)}\ntitle={e['title']}\n" for e in entries)
(OUT / 'chapters.txt').write_text(meta)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(OUT / 'preface.wav'), '-i', str(OUT / 'chapters.txt'), '-map_metadata', '1', '-c:a', 'aac', '-b:a', '128k', str(OUT / 'preface.m4b')], check=True)
total = len(master) / RATE
(OUT / 'track-index.json').write_text(json.dumps(dict(chapter='Preface', title='Preface', status='local draft, not reviewed or published', total_seconds=total, total_hhmmss=f'{int(total // 3600):02d}:{int(total % 3600 // 60):02d}:{int(total % 60):02d}',
    track_count=len(entries), built_at=datetime.now(timezone.utc).isoformat(), tracks=entries), ensure_ascii=False, indent=1) + '\n')
tx = ['Language Landscapes: Preface (transcript, adapted for listening)', '']
for e in entries: tx += [f"[{int(e['start_seconds'] // 60)}:{int(e['start_seconds'] % 60):02d}] {e['number']:02d}. {e['title']}", '', e['text'], '']
(OUT / 'preface-transcript.txt').write_text('\n'.join(tx))
print(f'Preface: {int(total // 60)}:{int(total % 60):02d}, {len(entries)} sections')
