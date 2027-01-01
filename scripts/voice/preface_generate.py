#!/usr/bin/env python3
"""Generate the Preface narration (first takes) with a hard credit cap, one request per section, no retries, receipts for each.

Voice Audio textbook Brett (YFSTx4cpyCxtRJUfMTo8), Eleven Multilingual v2, the settings used for the chapters. Inputs are supplements/audio/preface-2026-10/inputs/ID.txt
(speech text with the pronunciation-sheet respellings); the reader-facing wording is in sections.json / preface-scripts.md. Authorization: Brett, in chat, 2026-10-29:
"OK, find something useful to burn the tokens on and do it" (the account's leftover credits expire 1 November).
"""
import argparse, hashlib, json, os, subprocess, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path
R = Path(__file__).resolve().parents[2] / 'supplements/audio/preface-2026-10'
ap = argparse.ArgumentParser(); ap.add_argument('--cap', type=int, required=True); ap.add_argument('--take', type=int, default=1); ap.add_argument('--model', choices=['multilingual', 'flash'], default='multilingual'); ap.add_argument('ids', nargs='+'); a = ap.parse_args()
VOICE = 'YFSTx4cpyCxtRJUfMTo8'
if a.model == 'flash':  # repairs: Flash v2 with the main dictionary (accepted preposition rules) and the preface dictionary
    MODEL = 'eleven_flash_v2'; SETTINGS = {'speed': 1, 'stability': 0.5, 'similarity_boost': 0.75}
    _d = json.loads((R / 'production/preface-dictionary.json').read_text())
    LOCATORS = [{'pronunciation_dictionary_id': 'NiK2uLMYXuwUlJKLtCWE', 'version_id': '2rD40ivT3epxNuMtzda7'}, {'pronunciation_dictionary_id': _d['id'], 'version_id': _d['version_id']}]
else:
    MODEL = 'eleven_multilingual_v2'; SETTINGS = {'speed': 1, 'stability': 0.5, 'similarity_boost': 0.75, 'style': 0, 'use_speaker_boost': True}; LOCATORS = None
secret = subprocess.run(['/usr/bin/security', 'find-generic-password', '-a', os.environ['USER'], '-s', 'elevenlabs-api-key', '-w'], capture_output=True, text=True, check=True).stdout.rstrip('\r\n')
def call(method, path, body=None):
    req = urllib.request.Request('https://api.elevenlabs.io' + path, data=json.dumps(body).encode() if body else None, headers={'xi-api-key': secret, 'Content-Type': 'application/json', 'Accept': '*/*'}, method=method)
    return urllib.request.urlopen(req, timeout=300)
spent = sum(json.loads(p.read_text()).get('credits_charged', 0) for p in (R / 'receipts').glob('*-take-*.json'))
for ident in a.ids:
    text = (R / f'inputs/{ident}.txt').read_text(); audio = R / f'raw/{ident}-take-{a.take:02d}.mp3'; receipt = R / f'receipts/{ident}-take-{a.take:02d}.json'
    if receipt.exists() or audio.exists(): print(ident, 'already done; skipped'); continue
    est = int(len(text) * (0.23 if a.model == 'flash' else 0.45)) + 1; assert spent + est <= a.cap, f'cap: {spent}+{est}>{a.cap}'
    with call('GET', '/v1/user/subscription') as r: sub = json.load(r)
    left = sub['character_limit'] - sub['character_count']; assert left >= est, (left, est)
    body = {'text': text, 'model_id': MODEL, 'voice_settings': SETTINGS}
    if LOCATORS: body['pronunciation_dictionary_locators'] = LOCATORS
    rec = dict(id=ident, take=a.take, started_at=datetime.now(timezone.utc).isoformat(), characters=len(text), input_sha256=hashlib.sha256(text.encode()).hexdigest(), balance_before=left, cap=a.cap, spent_before=spent, request=body)
    try:
        with call('POST', f'/v1/text-to-speech/{VOICE}?output_format=mp3_44100_192', body) as r:
            data = r.read(); rec['headers'] = {k.lower(): v for k, v in r.headers.items() if k.lower() in ('character-cost', 'request-id', 'history-item-id')}
    except urllib.error.HTTPError as e:
        rec['error'] = [e.code, e.read().decode()[:400]]; receipt.write_text(json.dumps(rec, ensure_ascii=False, indent=2)); raise SystemExit(f'ERROR {ident} {rec["error"]}')
    audio.write_bytes(data); rec['sha256'] = hashlib.sha256(data).hexdigest(); rec['credits_charged'] = int(rec['headers']['character-cost']); spent += rec['credits_charged']
    receipt.write_text(json.dumps(rec, ensure_ascii=False, indent=2) + '\n'); print(ident, rec['characters'], 'chars,', rec['credits_charged'], 'credits; total', spent, flush=True)
