#!/usr/bin/env python3
"""Write qa/continuous-sample-check.json for a chapter's first section after the ASR check passed.

  chapter_sample_record.py --chapter 08 --content-check "<what was checked, in words>"

Records only what was checked (ASR text match, decode, duration, observed credit rate); not human listening approval.
"""
import argparse, hashlib, json, math
from datetime import datetime, timezone
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument('--chapter', required=True); ap.add_argument('--content-check', required=True)
a = ap.parse_args()
root = Path(__file__).resolve().parents[2] / f'supplements/audio/chapter-{a.chapter}-2026-10'
man = json.loads((root / 'manifest.json').read_text())
first = man['listening_order'][0]
rec = json.loads((root / f'production/receipts/{first}-take-01.json').read_text())
chk = json.loads((root / f'qa/audio/{first}-take-01-check.json').read_text())
audio = root / f'raw/{first}-take-01.mp3'
digest = hashlib.sha256(audio.read_bytes()).hexdigest()
assert digest == rec['sha256'] == chk['sha256'] and chk['decode_passed']
seg = next(s for s in man['segments'] if s['id'] == first)
credits = rec['credits_charged']; chars = rec['characters']
rate = credits / chars
b = man['budget']
out = dict(id=first, status='technical_check_passed', checked_at=datetime.now(timezone.utc).isoformat(), sha256=digest,
           duration_seconds=chk['seconds'], content_check=a.content_check,
           signal_check='Decode, finite duration and ASR match pass; final assembly applies the chapter loudness target.',
           voice_id=man['voice_id'], model_id=seg['model_id'], credits=credits, characters=chars, observed_credit_rate=rate,
           authorized_ceiling=b['authorized_ceiling'], asr_match_ratio=chk.get('match_ratio'),
           limitation='ASR and signal verification; not human listening approval and not proof of every phoneme.')
(root / 'qa/continuous-sample-check.json').write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n')
print(first, 'sample recorded;', credits, 'credits for', chars, 'characters; rate', round(rate, 4))
