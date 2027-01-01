#!/usr/bin/env python3
"""Zero-credit preflight and authorization record for one chapter's narration.

  chapter_preflight.py --chapter 08 preflight
      Read-only: voice, model rates, dictionary version and account balance
      into supplements/audio/chapter-NN-2026-10/production/preflight.json.
  chapter_preflight.py --chapter 08 authorize --ceiling 10000 --message "<Brett's words>"
      Record Brett's authorization in the manifest and production/authorization.json.
      Only run after the script is approved and Brett has said yes to this quote.

Neither command calls a synthesis endpoint. The API key stays in memory.
"""
import argparse, hashlib, json, os, re, subprocess, urllib.request
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
VOICE_ID = 'YFSTx4cpyCxtRJUfMTo8'


def now():
    return datetime.now(timezone.utc).isoformat()


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(p, d):
    q = p.with_suffix('.json.tmp')
    q.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    q.replace(p)


def get(path):
    secret = subprocess.run(['/usr/bin/security', 'find-generic-password', '-a', os.environ['USER'], '-s', 'elevenlabs-api-key', '-w'],
                            capture_output=True, text=True, check=True).stdout.rstrip('\r\n')
    request = urllib.request.Request('https://api.elevenlabs.io' + path, headers={'xi-api-key': secret})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--chapter', required=True)
    ap.add_argument('command', choices=['preflight', 'authorize'])
    ap.add_argument('--ceiling', type=int)
    ap.add_argument('--message')
    args = ap.parse_args()
    assert re.fullmatch(r'[0-9]{2}', args.chapter)
    root = PROJECT / f'supplements/audio/chapter-{args.chapter}-2026-10'
    manifest_path = root / 'manifest.json'
    man = json.loads(manifest_path.read_text())

    if args.command == 'preflight':
        voice = get('/v1/voices/' + VOICE_ID)
        subscription = get('/v1/user/subscription')
        locator = man['pronunciation_dictionary_locator']
        dictionary = get('/v1/pronunciation-dictionaries/' + locator['pronunciation_dictionary_id'])
        assert dictionary['latest_version_id'] == locator['version_id'], 'Dictionary version moved; inspect before generating'
        models = [m for m in get('/v1/models') if m['model_id'] in ('eleven_flash_v2', 'eleven_multilingual_v2', 'eleven_v4')]
        out = dict(checked_at=now(),
                   voice=dict(voice_id=voice['voice_id'], name=voice['name'], category=voice['category'],
                              high_quality_base_model_ids=voice['high_quality_base_model_ids']),
                   models=[dict(model_id=m['model_id'], model_rates=m['model_rates']) for m in models],
                   subscription={k: subscription[k] for k in ['tier', 'character_count', 'character_limit', 'next_character_count_reset_unix']},
                   available_credits=subscription['character_limit'] - subscription['character_count'],
                   dictionary=dict(id=dictionary['id'], latest_version_id=dictionary['latest_version_id'],
                                   latest_version_rules_num=dictionary['latest_version_rules_num']))
        save(root / 'production/preflight.json', out)
        print('preflight written;', out['available_credits'], 'credits available;', out['subscription']['tier'])
        return

    assert args.ceiling and args.message, 'authorize needs --ceiling and --message (Brett\'s words)'
    assert man.get('script_status') == 'approved', 'Script is not approved'
    assert sha(root / f'chapter-{args.chapter}-scripts.md') == man['review_sha256'], 'Approved script and manifest disagree; rerun the prepare script'
    record = dict(user_message=args.message, recorded_at=now(), authorized_ceiling=args.ceiling,
                  context=f'Chapter {int(args.chapter)} script approved; quote {man["budget"].get("proposed_ceiling")} credits.',
                  continuous_sample=f'Generate {man["listening_order"][0]} first, check content and actual charge before the remaining first takes.')
    save(root / 'production/authorization.json', record)
    man['budget'].update(status='authorized', generation_authorized=True, authorized_ceiling=args.ceiling, authorization=record)
    save(manifest_path, man)
    print('authorized ceiling', args.ceiling)


if __name__ == '__main__':
    main()
