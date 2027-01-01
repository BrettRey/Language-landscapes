#!/usr/bin/env python3
"""Replace one sentence of a Preface section with a regenerated donor sentence, cutting at word boundaries found by local speech recognition (whisper.cpp,
word timestamps). Writes edited/ID-edit-01.mp3 (plus a .json log). Local only; no synthesis calls.

Each job: section id, base take file, the first words of the sentence to replace, the first words of the sentence that follows (None = end of audio), and the donor.
"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chapter_assemble as ca
R = Path(__file__).resolve().parents[2] / 'supplements/audio/preface-2026-10'; RATE = ca.RATE
TMP = Path('/private/tmp/claude-502/-Users-brettreynolds-projects-LLM-CLI-projects-books-language-landscapes/0f42b5b0-9076-4907-bde5-b3dfbc11fa89/scratchpad')
MODEL = str(Path.home() / '.cache/whisper.cpp/ggml-small.en.bin')
JOBS = [
    dict(id='A05', base='raw/A05-take-01.mp3', start=None, next='although the examples', donor='raw/A05s1-take-01.mp3', why='TESL read as an acronym (Tessel), per Brett 2026-10-29'),
    dict(id='M04', base='raw/M04-take-01.mp3', start='for grammar focused courses', next='cross references', donor='raw/M04s3-take-01.mp3', why='"lexical classes" changed to "lexical categories", per Brett 2026-10-29'),
    dict(id='M07', base='raw/M07-take-02.mp3', start=None, next='what nearly all share', donor='raw/M07s1-take-02.mp3', why='Azar-Hagen and Celce-Murcia pronunciations, per Brett 2026-10-29'),
    dict(id='C09', base='raw/C09-take-02.mp3', start='while most of the', next='many of these', donor='raw/C09s1-take-01.mp3', why='Ontario pronunciation, per Brett 2026-10-29'),
]
def words(path):
    wav = TMP / 'sp.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(path), '-ar', '16000', '-ac', '1', str(wav)], check=True)
    subprocess.run(['whisper-cli', '-m', MODEL, '-f', str(wav), '-oj', '-ml', '1', '-sow', '-of', str(TMP / 'sp')], check=True, capture_output=True)
    out = []
    for t in json.loads((TMP / 'sp.json').read_text())['transcription']:
        w = re.sub(r"[^a-z' ]", ' ', t['text'].lower().replace('-', ' ')).strip()
        parts = w.split()
        for k, x in enumerate(parts):  # a hyphenated token becomes several words sharing its time span
            a0, a1 = t['offsets']['from'] / 1000, t['offsets']['to'] / 1000; step = (a1 - a0) / len(parts); out.append((x, a0 + k * step, a0 + (k + 1) * step))
    return out
def locate(ws, phrase):
    toks = phrase.split(); flat = [w for w, _, _ in ws]
    for i in range(len(flat) - len(toks) + 1):
        if all(flat[i + k] == toks[k] for k in range(len(toks))): return i
    raise SystemExit(f'phrase not found: {phrase!r} in {" ".join(flat)}')
def env_min(a, t0, t1):
    lo, hi = max(0, round(t0 * RATE)), min(len(a), round(t1 * RATE)); win = round(.01 * RATE)
    best, bi = 9, lo
    for i in range(lo, max(lo + 1, hi - win), win // 2 or 1):
        r = float(np.sqrt(np.mean(a[i:i + win] ** 2)))
        if r < best: best, bi = r, i + win // 2
    return bi
def active_rms(x):
    f = np.abs(x) > .02 * np.max(np.abs(x)); return float(np.sqrt(np.mean(x[f] ** 2)))
for j in JOBS:
    base = ca.samples(R / j['base']).astype(np.float32); ws = words(R / j['base']); dpath = R / j['donor']
    d = ca.silence_trim(ca.samples(dpath)).astype(np.float32)
    ia = 0 if j['start'] is None else locate(ws, j['start']); ib = locate(ws, j['next']) if j['next'] else None
    # cut inside the pause before each boundary word (lowest energy between the previous word's end and the boundary word's start)
    def cut(i):
        prev_end = ws[i - 1][2] if i > 0 else 0.0; return env_min(base, prev_end, ws[i][1])
    ca_ = 0 if j['start'] is None else cut(ia); cb = len(base) if ib is None else cut(ib)
    head, tail = base[:ca_], base[cb:]
    # match the donor's level to the speech it joins
    ref = [x for x in (head[-RATE * 3:] if len(head) > RATE else None, tail[:RATE * 3] if len(tail) > RATE else None) if x is not None]
    if ref: d = d * (np.mean([active_rms(x) for x in ref]) / active_rms(d))
    fade = round(.008 * RATE); gap = np.zeros(round(.12 * RATE), dtype=np.float32)
    def join(x, y):
        n = min(fade, len(x), len(y)); 
        if n == 0: return np.concatenate([x, y])
        x2, y2 = x.copy(), y.copy(); x2[-n:] *= np.linspace(1, 0, n); y2[:n] *= np.linspace(0, 1, n); return np.concatenate([x2, y2])
    new = join(join(head, d) if len(head) else d, np.concatenate([gap, tail]) if len(tail) else gap)
    out = R / 'edited'; out.mkdir(exist_ok=True); wav = out / f"{j['id']}-edit-01.wav"; mp3 = out / f"{j['id']}-edit-01.mp3"
    ca.write_wav(wav, new); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(wav), '-c:a', 'libmp3lame', '-b:a', '192k', str(mp3)], check=True); wav.unlink()
    (out / f"{j['id']}-edit-01.json").write_text(json.dumps(dict(j, base_words=[w for w, _, _ in ws], cut_start_s=ca_ / RATE, cut_end_s=cb / RATE, replaced_words=[w for w, _, _ in ws[ia:ib]],
        donor_seconds=len(d) / RATE, result_seconds=len(new) / RATE), indent=1))
    print(j['id'], f"replaced {' '.join(w for w, _, _ in ws[ia:ib])!r} ({ca_ / RATE:.2f}-{cb / RATE:.2f}s) with {len(d) / RATE:.1f}s donor; result {len(new) / RATE:.1f}s")
