#!/usr/bin/env python3
"""Upload one chapter's staged media to a draft GitHub release, verify every asset's size and sha256, then publish the release.

    chapter_publish_release.py --chapter 07      (Brett gave the explicit go on 2026-10-29: "yes")
Models chapter-05-2026-10/production/publish.py. Never replaces a public release; the release is created as a draft, never marked latest.
"""
import argparse, json, subprocess
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; AUDIO = ROOT / 'supplements/audio'; REPO = 'BrettRey/brettreynolds.github.io'
TITLES = {'preface': 'Preface', '07': 'Speech and the sound system', '08': 'Analysing vocabulary', '10': 'Questions and interrogatives', '11': 'Negation', '16': 'Pragmatics', '17': 'Conversations'}
ap = argparse.ArgumentParser(); ap.add_argument('--chapter', required=True); ap.add_argument('--notes-only', action='store_true', help='only rewrite the notes of an existing public release; upload nothing'); args = ap.parse_args(); c = args.chapter
stage = AUDIO / ('preface-2026-10/staging/release' if c == 'preface' else f'publication-staging-2026-10/release/chapter-{c}'); pay = json.loads((stage / 'payload.json').read_text()); tag = pay['tag']; assert pay['repo'] == REPO
base = AUDIO / ('preface-2026-10' if c == 'preface' else f'chapter-{c}-2026-10'); idx = json.loads((base / 'final/track-index.json').read_text())
def run(a): return subprocess.run(a, check=True, capture_output=True, text=True).stdout.strip()
files = [(stage / a['name']).resolve() for a in pay['assets']]
for f, a in zip(files, pay['assets']): assert f.stat().st_size == a['bytes'], f
dur = idx['total_hhmmss']; h, m, s = (int(x) for x in dur.split(':'))
label = 'Preface' if c == 'preface' else f'Chapter {int(c)}'; url_path = 'preface' if c == 'preface' else f'chapter-{c}'
heading = f'Language Landscapes: {label}' + ('' if c == 'preface' else f', {TITLES[c]}')
tail = 'Adapted for listening; where it departs from the printed text, the book’s errata page says so.' if c == 'preface' else 'Adapted from the chapter with the corrections listed on the book’s errata page.'
what = 'Listen and read the transcript' if c == 'preface' else 'Listen, read the transcript, and consult the written reference'
length = (f'{h} hour{"s" if h != 1 else ""}, ' if h else '') + f'{m} minute{"s" if m != 1 else ""}, {s} second{"s" if s != 1 else ""}'
notes = (f'{heading}\n\nComplete audio companion: {length}; {len(idx["tracks"])} navigable sections. '
         f'AI narration using Brett Reynolds’s approved voice. {tail}\n\n'
         f'{what}: https://brettreynolds.ca/language-landscapes/audio/{url_path}/\n\nCC BY 4.0.\n')
notes_file = stage / 'release-notes.txt'; notes_file.write_text(notes)
if args.notes_only:
    run(['gh', 'release', 'edit', tag, '--repo', REPO, '--notes-file', str(notes_file)]); print(f'{label}: release notes updated'); raise SystemExit
probe = subprocess.run(['gh', 'release', 'view', tag, '--repo', REPO, '--json', 'databaseId,isDraft'], capture_output=True, text=True)
if probe.returncode:
    assert 'release not found' in probe.stderr.lower(), probe.stderr
    run(['gh', 'release', 'create', tag, '--repo', REPO, '--draft', '--latest=false', '--title', f'Language Landscapes — {label} audio companion', '--notes-file', str(notes_file)])
ref = json.loads(run(['gh', 'release', 'view', tag, '--repo', REPO, '--json', 'databaseId,isDraft'])); assert ref['isDraft'], 'Never replace a public release in place'
def assets(): return {x['name']: x for x in json.loads(run(['gh', 'api', f'repos/{REPO}/releases/{ref["databaseId"]}']))['assets']}
have = assets(); missing = [str(f) for f, a in zip(files, pay['assets']) if a['name'] not in have]
for i in range(0, len(missing), 10):
    run(['gh', 'release', 'upload', tag, '--repo', REPO] + missing[i:i + 10]); print(c, 'uploaded', min(i + 10, len(missing)), 'of', len(missing), flush=True)
have = assets(); assert len(have) == len(pay['assets']), (len(have), len(pay['assets']))
for a in pay['assets']:
    x = have[a['name']]; assert x['size'] == a['bytes'] and x['digest'] == 'sha256:' + a['sha256'], a['name']
run(['gh', 'release', 'edit', tag, '--repo', REPO, '--draft=false', '--latest=false'])
rep = dict(verified_at=datetime.now(timezone.utc).isoformat(), release_id=ref['databaseId'], tag=tag, all_sizes_and_sha256_match=True, asset_count=len(have))
((base / 'production' if c != 'preface' else base) / 'upload-verification-2026-10-29.json').write_text(json.dumps(rep, indent=1) + '\n')
print(f'{label}: published {len(have)} verified assets; release {ref["databaseId"]}', flush=True)
