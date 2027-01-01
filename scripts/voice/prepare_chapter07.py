#!/usr/bin/env python3
"""Prepare or verify the Chapter 7 review package. No synthesis calls."""
from __future__ import annotations
import argparse, hashlib, json, math, re, unicodedata
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
ROOT = PROJECT / 'supplements/audio/chapter-07-2026-10'
REVIEW = ROOT / 'chapter-07-scripts.md'
SOURCE = PROJECT / 'chapters/07 the sound system.tex'
SNAPSHOT = ROOT / 'source/chapter-07.tex'
LIMIT = 5000
RESERVE = .15
CALIBRATION = 500

def sha(s): return hashlib.sha256(s if isinstance(s, bytes) else s.encode()).hexdigest()
def rel(p): return str(p.relative_to(PROJECT))
def put(p, d): p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
def region(text, name, body):
    pat = rf'<!-- generated:{name} -->\n.*?\n<!-- /generated:{name} -->'
    out, n = re.subn(pat, lambda _: f'<!-- generated:{name} -->\n\n{body}\n\n<!-- /generated:{name} -->', text, flags=re.S)
    assert n == 1, name
    return out

def generation_text(text):
    substitutions = []
    rules = [(r'\bNPs\b', 'N-Ps'), (r'\bNP\b', 'N-P'),
             (r'\bVPs\b', 'V-Ps'), (r'\bVP\b', 'V-P'),
             (r'\bDPs\b', 'D-Ps'), (r'\bDP\b', 'D-P'),
             (r'\bPP\b', 'P-P'), (r'\bCGEL\b', 'sea gel'),
             (r'\bNICER\b', 'nicer'),
             (r'\bIPA\b', 'I-P-A'), (r'\bESL\b', 'E-S-L'), (r'\bschwa\b', 'shwah')]
    for pattern, replacement in rules:
        text, n = re.subn(pattern, replacement, text)
        if n: substitutions.append(dict(pattern=pattern, replacement=replacement, occurrences=n))
    # Spell isolated written contractions; leave contractions inside words intact.
    for form, letters in [('ll','L-L'),('ve','V-E'),('re','R-E'),('d','D'),('s','S'),('m','M')]:
        pattern = rf"(?<!\w)'{form}\b"
        replacement = 'apostrophe ' + letters
        text, n = re.subn(pattern, replacement, text)
        if n: substitutions.append(dict(pattern=pattern, replacement=replacement, occurrences=n))
    return text, substitutions

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()
    state = ROOT / 'review-state.json'
    if state.exists() and json.loads(state.read_text()).get('status') == 'in_review':
        raise SystemExit('Human review is active; wait for Done Reviewing before reading or changing this draft.')
    mp = ROOT / 'manifest.json'
    old = json.loads(mp.read_text()) if mp.exists() else {}
    if not args.check and (old.get('takes') or old.get('script_status') == 'approved'):
        raise SystemExit('Preserve the approved/generated edition before preparing a revision.')
    assert SOURCE.read_bytes() == SNAPSHOT.read_bytes(), 'Current source differs from snapshot'
    cfg = json.loads((ROOT/'source-map.json').read_text())
    basis = json.loads((ROOT/'production/budget-basis.json').read_text())
    contexts = json.loads((ROOT/'language-contexts.json').read_text())
    assert sha(SNAPSHOT.read_bytes()) == basis['source_sha256'] == cfg['source_snapshot_sha256']
    assert basis['voice']['voice_id'] == 'YFSTx4cpyCxtRJUfMTo8' and basis['voice']['name'] == 'Audio textbook Brett'
    text = REVIEW.read_text()
    assert text.startswith('# '), 'No opening YAML frontmatter in Roughdraft'
    pairs = re.findall(r'<!-- speech:([A-Z][0-9]{2}) -->\n(.*?)\n<!-- /speech -->', text, re.S)
    assert [k for k,v in pairs] == cfg['order']
    assert len(set(cfg['order'])) == len(cfg['order'])
    headings = dict(re.findall(r'^### ([A-Z][0-9]{2}) · (.+)$', text, re.M))
    assert set(headings) == set(cfg['order'])
    segments = []; inputs = {}
    rate = basis['observed_chapter4_rates']['eleven_flash_v2']['planning_rate']
    mrate = basis['observed_chapter4_rates']['eleven_multilingual_v2']['planning_rate']
    v4rate = basis['observed_v4_test_rate']['planning_rate']
    overrides = cfg['model_overrides']
    assert set(overrides) <= set(cfg['order']) and set(overrides.values()) <= {'eleven_v4'}
    model_rate = {'eleven_flash_v2': rate, 'eleven_v4': v4rate}
    for key, value in pairs:
        assert value == value.strip() == unicodedata.normalize('NFC', value), key
        assert not re.search(r'\{(?:>>|==|\+\+|--|~~|#)|<!--|[<>\[\]*/]|\\[A-Za-z]|UNKNOWN|@@', value), key
        submitted, changes = generation_text(value)
        assert 0 < len(submitted) <= LIMIT, key
        inputs[key] = submitted
        segments.append(dict(id=key, subject=headings[key], characters=len(submitted), written_characters=len(value), words=len(value.split()), sha256=sha(submitted), written_sha256=sha(value), input_file=rel(ROOT/'inputs'/f'{key}.txt'), model_id=overrides.get(key, 'eleven_flash_v2'), pronunciation_substitutions=changes, estimated_first_take_credits=math.ceil(len(submitted)*model_rate[overrides.get(key, 'eleven_flash_v2')])))
    language_inputs = []
    for lang, context in contexts.items():
        value = context['text']
        assert value == value.strip() == unicodedata.normalize('NFC',value)
        assert context['voice_id'] == basis['voice']['voice_id'] and context['model_id'] == 'eleven_multilingual_v2'
        assert value in text and len(value) <= LIMIT
        for t in context['targets']:
            assert value[t['start_character']:t['end_character']] == t['text']
            assert t['written'] in dict(pairs)[t['section']]
        language_inputs.append(dict(language=lang,characters=len(value),sha256=sha(value),input_file=rel(ROOT/'language-inputs'/f'{lang}.txt'),model_id=context['model_id'],voice_id=context['voice_id'],targets=context['targets'],estimated_first_take_credits=math.ceil(len(value)*mrate)))
    words = sum(s['words'] for s in segments)
    chars = sum(s['characters'] for s in segments)
    lchars = sum(s['characters'] for s in language_inputs)
    english_first = sum(s['estimated_first_take_credits'] for s in segments)
    language_first = sum(s['estimated_first_take_credits'] for s in language_inputs)
    first = english_first + language_first
    n_v4 = sum(s['model_id'] == 'eleven_v4' for s in segments)
    v4chars = sum(s['characters'] for s in segments if s['model_id'] == 'eleven_v4')
    v4first = sum(s['estimated_first_take_credits'] for s in segments if s['model_id'] == 'eleven_v4')
    repair = math.ceil(first * RESERVE)
    ceiling = math.ceil((first + repair + CALIBRATION)/1000)*1000
    prior = json.loads((PROJECT/'supplements/audio/chapter-04-2026-10/manifest.json').read_text())
    pace = prior['spoken_words'] / (prior['delivery']['duration_seconds']/60)
    minutes = words/pace
    bounds = [math.floor(minutes/5)*5, math.ceil(minutes/5)*5 + 5]
    balance = basis['available_credits']
    observed = basis['observed_chapter4_rates']['eleven_flash_v2']
    approval_note = ('**The narration script is approved. No Chapter 7 audio has been generated; the production allowance is still proposed, not authorized.**'
                     if cfg['script_status'] == 'approved' else
                     '**This is a script and quote for review. No Chapter 7 audio has been generated; the production allowance is proposed, not authorized.**')
    counts = f'''| Item | Estimate |
| --- | ---: |
| Narration sections | {len(segments)}, of which {n_v4} on Eleven v4 |
| Words in the written narration | {words:,} |
| Exact English generation-input characters | **{chars:,}** |
| Additional language-context characters | {lchars:,}, across {len(language_inputs)} requests |
| Characters on Eleven v4 | {v4chars:,} (about {round(v4first/100)*100:,} credits at 0.44 per character) |
| First takes, including the language contexts | About {round(first/100)*100:,} credits |
| Targeted repair reserve, 15% | About {round(repair/100)*100:,} credits |
| Additional pronunciation/calibration allowance | {CALIBRATION:,} credits |
| **Proposed production allowance** | **{ceiling:,} credits** |
| Account balance reported on 28 October | {balance:,} credits |
| Balance after spending the entire allowance | {balance-ceiling:,} credits |

Estimated listening time: **{bounds[0]}–{bounds[1]} minutes**, before learner-controlled pauses. The estimate uses the effective pace of the completed Chapter 4 companion; spelling out forms and reading tables can affect the pace.

The cost estimate uses today's observed Chapter 4 charges: {observed['credits']:,} credits for {observed['characters']:,} English characters across {observed['first_take_requests']} first takes. Planning rates are rounded conservatively to 0.22 credits per character for Flash v2, 0.44 for Eleven v4 (observed in the 28 October test) and 0.441 for Multilingual v2, with each request rounded up. The model API's nominal multipliers are also saved in the budget record; these observed charges are not a guaranteed tariff. Recheck the first actual charge and stop if the projected chapter cost would exceed the agreed allowance. The reserve is not a target to spend.

Counts include spaces, punctuation, paragraph breaks, and speech-request substitutions such as VP → V-P, NICER → nicer, and spelling isolated contractions. Inputs have no final newline and are capped at {LIMIT:,} characters. This chapter has no language-context requests.

{approval_note}'''
    source_lines = SNAPSHOT.read_text().splitlines()
    dispositions = []; coverage = ['| Source lines | Material | Treatment | Input |','| --- | --- | --- | --- |']
    for row in cfg['coverage']:
        assert set(row['ids']) <= set(cfg['order'])
        coverage.append(f"| {row['lo']}–{row['hi']} | {row['label']} | {row['treatment']} | {', '.join(row['ids']) or 'Written reference'} |")
        for n in range(row['lo'],row['hi']+1):
            line=source_lines[n-1].strip()
            treatment='blank' if not line else 'inactive comment' if line.startswith('%') else row['treatment']
            dispositions.append(dict(line=n,material=row['label'],disposition=treatment,inputs=row['ids']))
    assert [d['line'] for d in dispositions] == list(range(1,len(source_lines)+1))
    table=['| Input | Subject | Submitted characters | Words | Model |','| --- | --- | ---: | ---: | --- |']
    table += [f"| {s['id']} | {s['subject']} | {s['characters']:,} | {s['words']:,} | {'Eleven v4' if s['model_id'] == 'eleven_v4' else 'Flash v2'} |" for s in segments]
    table += [f"| {s['language']} context | Production-only donor context | {s['characters']:,} | — | Multilingual v2 |" for s in language_inputs]
    updated=region(region(region(text,'counts',counts),'coverage','\n'.join(coverage)),'segments','\n'.join(table))
    transcript='\n\n'.join(v for _,v in pairs)+'\n'
    payload=dict(source=dict(path=rel(SOURCE),snapshot=rel(SNAPSHOT),sha256=sha(SNAPSHOT.read_bytes()),lines=len(source_lines)),review_sha256=sha(updated),source_map_sha256=sha((ROOT/'source-map.json').read_bytes()),spoken_words=words,estimated_minutes=bounds,listening_order=cfg['order'],pause_after=cfg['pause_after'],answer_segments=[],segments=segments,language_inputs=language_inputs,line_dispositions=dispositions,open_questions=cfg['open_questions'],script_status=cfg['script_status'],review_preferences=cfg['review_preferences'])
    if args.check:
        assert text==updated,'Generated review tables are stale'
        assert all(old[k]==v for k,v in payload.items()),'Manifest is stale'
        for key,value in inputs.items(): assert (ROOT/'inputs'/f'{key}.txt').read_bytes()==value.encode()
        for lang,ctx in contexts.items(): assert (ROOT/'language-inputs'/f'{lang}.txt').read_bytes()==ctx['text'].encode()
        assert (ROOT/'transcript.txt').read_text()==transcript
        assert old['budget']['proposed_ceiling']==ceiling
        print(f'Verified {len(segments)} sections, {chars:,} English + {lchars:,} context characters, {words:,} words; all {len(source_lines)} source lines; proposed {ceiling:,} credits.')
        return
    assert REVIEW.read_text()==text,'Review changed during preparation'
    for key,value in inputs.items(): (ROOT/'inputs'/f'{key}.txt').write_text(value)
    for lang,ctx in contexts.items(): (ROOT/'language-inputs'/f'{lang}.txt').write_text(ctx['text'])
    (ROOT/'transcript.txt').write_text(transcript)
    REVIEW.write_text(updated)
    payload.update(schema_version=1,prepared_at=datetime.now(timezone.utc).isoformat(),review_file=rel(REVIEW),production_status='not_started',model_overrides=overrides,v4_settings=dict(stability=.5,similarity_boost=.75),voice_name=basis['voice']['name'],voice_id=basis['voice']['voice_id'],external_voice_allowed=False,model_name='Eleven Flash v2',model_id='eleven_flash_v2',model_status='carry_forward_Chapter_4_route',settings=dict(speed=1,stability=.5,similarity_boost=.75),multilingual_settings=dict(speed=1,stability=.5,similarity_boost=.75,style=0,use_speaker_boost=True),pronunciation_dictionary_locator=prior['pronunciation_dictionary_locator'],output_format='mp3_44100_192',budget=dict(status='proposed',generation_authorized=False,exact_english_input_characters=chars,language_context_characters=lchars,estimated_first_take_credits=first,english_first_take_credits=english_first,language_first_take_credits=language_first,repair_fraction=RESERVE,repair_reserve=repair,calibration_allowance=CALIBRATION,proposed_ceiling=ceiling,available_credits=balance,account_checked_at=basis['checked_at'],rate_basis=rel(ROOT/'production/budget-basis.json'),max_targeted_repairs_per_defective_passage=2,recheck_account_and_rate_before_generation=True),takes=[],reused_audio=[])
    put(mp,payload)
    print(f'Prepared {len(segments)} sections; {words:,} words; {chars:,} English + {lchars:,} language characters; {bounds[0]}–{bounds[1]} minutes; proposed {ceiling:,} credits.')

if __name__=='__main__':main()
