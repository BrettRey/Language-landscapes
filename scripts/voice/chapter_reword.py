#!/usr/bin/env python3
"""Generate one reworded replacement sentence (a 'donor') for a finished section, with a hard credit cap and a receipt.

    chapter_reword.py --chapter 17 --id M05 --name M05-reword-01 --cap 120 --text-file new.txt --authorization "Brett, ..."

Uses the section's own model, voice settings and pronunciation dictionary from the approved manifest. Writes
production/rewording/NAME.mp3 and NAME.json (request, character count, credits charged, sha256). One request, no retries.
The donor is spliced in by chapter_assemble.py through production/assembly-overrides.json ('new_text').
"""
import argparse, hashlib, json, os, subprocess, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path
PROJECT = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('--chapter', required=True); ap.add_argument('--id', required=True); ap.add_argument('--name', required=True)
ap.add_argument('--cap', type=int, required=True); ap.add_argument('--text-file', type=Path, required=True); ap.add_argument('--authorization', required=True)
a = ap.parse_args()
root = PROJECT / f'supplements/audio/chapter-{a.chapter}-2026-10'; out = root / 'production/rewording'; out.mkdir(exist_ok=True)
man = json.loads((root / 'manifest.json').read_text()); seg = next(s for s in man['segments'] if s['id'] == a.id)
text = a.text_file.read_text().strip(); model = seg['model_id']
settings = man['multilingual_settings'] if model == 'eleven_multilingual_v2' else man['v4_settings'] if model == 'eleven_v4' else man['settings']
rate = {'eleven_flash_v2': 0.23}.get(model, 0.45); est = int(len(text) * rate) + 1
assert est <= a.cap, f'estimate {est} exceeds cap {a.cap}'
audio, receipt = out / f'{a.name}.mp3', out / f'{a.name}.json'; assert not audio.exists() and not receipt.exists(), 'one request only'
secret = subprocess.run(['/usr/bin/security', 'find-generic-password', '-a', os.environ['USER'], '-s', 'elevenlabs-api-key', '-w'], capture_output=True, text=True, check=True).stdout.rstrip('\r\n')
def call(method, path, body=None):
    req = urllib.request.Request('https://api.elevenlabs.io' + path, data=json.dumps(body).encode() if body else None, headers={'xi-api-key': secret, 'Content-Type': 'application/json', 'Accept': '*/*'}, method=method)
    return urllib.request.urlopen(req, timeout=300)
with call('GET', '/v1/user/subscription') as r: sub = json.load(r)
left = sub['character_limit'] - sub['character_count']; assert left >= est, (left, est)
body = {'text': text, 'model_id': model, 'voice_settings': settings}
if model == 'eleven_flash_v2': body['pronunciation_dictionary_locators'] = [man['pronunciation_dictionary_locator']]
rec = dict(name=a.name, chapter=a.chapter, id=a.id, started_at=datetime.now(timezone.utc).isoformat(), characters=len(text), estimate=est, cap=a.cap, balance_before=left, authorization=a.authorization, request=body)
try:
    with call('POST', f'/v1/text-to-speech/{man["voice_id"]}?output_format=mp3_44100_192', body) as r:
        data = r.read(); rec['headers'] = {k.lower(): v for k, v in r.headers.items() if k.lower() in ('character-cost', 'request-id', 'history-item-id')}
except urllib.error.HTTPError as e:
    rec['error'] = [e.code, e.read().decode()[:400]]; receipt.write_text(json.dumps(rec, ensure_ascii=False, indent=2)); raise SystemExit(f'ERROR {rec["error"]}')
audio.write_bytes(data); rec['sha256'] = hashlib.sha256(data).hexdigest(); rec['credits_charged'] = int(rec['headers']['character-cost'])
receipt.write_text(json.dumps(rec, ensure_ascii=False, indent=2) + '\n'); print(a.name, rec['characters'], 'chars,', rec['credits_charged'], 'credits')
