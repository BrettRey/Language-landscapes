#!/usr/bin/env python3
"""Pronunciation repairs after Brett's listening check (2026-10-28), run through chapter_generate.py repair takes (take 2).

Brett's choices from the A/B tests (Chapter 11 production/pron-test): ne -> "neh"; negator -> ARPAbet N IH0 G EY1 T ER0;
Old English -> main stress on English (phoneme tag), with "Old English" placed phrase-finally in the script; "ify" -> "iffee";
Japanese carriers in kana. Each repair is the smallest sentence span that contains the target words.
"""
import json, re, subprocess, sys
from pathlib import Path
PROJECT = Path(__file__).resolve().parents[2]
GEN = PROJECT / 'scripts/voice/chapter_generate.py'
AUTH = ("Brett, in chat, 2026-10-28: picked the pronunciation fixes from the A/B tests ('1 is good', '6 is good', '5 is the best', "
        "'ne is ok in 1 & 4', 'The Japanese is fixed') after his listening check; repairs run inside the chapter ceiling he authorized")
def ph(word, arpa): return f'<phoneme alphabet="cmu-arpabet" ph="{arpa}">{word}</phoneme>'
ELEVEN = {
    'negators': ph('negators', 'N IH0 G EY1 T ER0 Z'), 'negator': ph('negator', 'N IH0 G EY1 T ER0'),
    'ne': 'neh', 'Old English': ph('Old English', 'OW2 L D IH1 NG G L IH0 SH'),
}
def run(ch, ident, passage, replacements, reason, whole=False):
    root = PROJECT / f'supplements/audio/chapter-{ch}-2026-10/production/repairs'
    pf = root / f'{ident}-take-02-passage.txt'; pf.write_text(passage)
    args = [sys.executable, str(GEN), '--chapter', ch, ident, '--take', '2', '--reason', reason, '--repair-text', str(pf)]
    if replacements:
        of = root / f'{ident}-take-02-overrides.json'
        of.write_text(json.dumps(dict(authorization=AUTH, ids=[ident], replacements=replacements), ensure_ascii=False, indent=2))
        args += ['--speech-overrides', str(of)]
    out = subprocess.run(args, capture_output=True, text=True)
    print((out.stdout + out.stderr).strip().splitlines()[-1], flush=True)
    if out.returncode: print(out.stdout[-800:], out.stderr[-800:]); sys.exit(1)

def main():
    r11 = PROJECT / 'supplements/audio/chapter-11-2026-10'
    plan = json.loads(Path('/tmp/ch11-repair-plan.json').read_text())
    # Japanese carriers first (whole-text repairs, kana)
    man = json.loads((r11 / 'manifest.json').read_text())
    for item in man['language_inputs']:
        if item['language'] in ('ja1', 'ja2'):
            ident = item['language'].upper() + '01'
            run('11', ident, (PROJECT / item['input_file']).read_text(), None, 'Japanese carrier was a mixture of proper and mangled sounds (kanji readings); regenerated in kana')
    for ident, passage in plan.items():
        reps = {k: v for k, v in ELEVEN.items() if re.search(r'\b' + re.escape(k) + r'\b', passage)}
        if ident == 'J07': continue  # Eleven v4: phoneme tags not verified; left for Brett's decision
        run('11', ident, passage, reps, 'Brett confirmed wrong pronunciation of "ne", "negator" or "Old English" phrasing in listening check')
    t = (PROJECT / 'supplements/audio/chapter-08-2026-10/inputs/D02.txt').read_text()
    m = re.search(r'[^.?!]*“ify”[^.?!]*[.?!]', t)
    run('08', 'D02', m.group(0).strip() if False else t[t.index(m.group(0)):t.index(m.group(0)) + len(m.group(0))].strip(), {'ify': 'iffee'},
        'Brett confirmed the suffix "ify" was pronounced wrongly in listening check')

if __name__ == '__main__':
    main()
