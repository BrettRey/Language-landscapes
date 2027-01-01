#!/usr/bin/env python3
"""ASR the assembled tracks that carry edits (repairs, language splices, overrides) and compare with the written script.
Zero credits. Writes qa/assembled-check.json. Usage: chapter_check_assembled.py --chapter NN"""
import argparse, difflib, json, re, subprocess
from pathlib import Path
PROJECT = Path(__file__).resolve().parents[2]
MODEL = Path.home() / '.cache/whisper.cpp/ggml-small.en.bin'
def toks(s): return re.sub(r'[^a-z0-9\s]', ' ', re.sub(r'</?(?:phoneme|break)[^>]*>', '', s).lower().replace('’', "'").replace("'", '')).split()
ap = argparse.ArgumentParser(); ap.add_argument('--chapter', required=True); a = ap.parse_args(); ch = a.chapter.zfill(2)
ROOT = PROJECT / f'supplements/audio/chapter-{ch}-2026-10'
idx = json.loads((ROOT / 'final/track-index.json').read_text()); out = []
for t in idx['tracks']:
    if not t['edits']: continue
    wav = ROOT / 'final' / t['wav']; base = ROOT / 'qa/audio' / f'{t["id"]}-assembled'
    subprocess.run(['whisper-cli', '-m', str(MODEL), '-f', str(wav), '-l', 'en', '-otxt', '-of', str(base), '-np'], capture_output=True, check=True)
    asr = Path(str(base) + '.txt').read_text().strip(); e, r = toks(t['text']), toks(asr)
    sm = difflib.SequenceMatcher(None, e, r, autojunk=False)
    diffs = [(op, ' '.join(e[i1:i2]), ' '.join(r[j1:j2])) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']
    out.append(dict(id=t['id'], edits=t['edits'], match=round(sm.ratio(), 3), differences=diffs, asr_text=asr))
    print(t['id'], round(sm.ratio(), 3), [x for x in diffs][:8])
(ROOT / 'qa/assembled-check.json').write_text(json.dumps(out, ensure_ascii=False, indent=2))
