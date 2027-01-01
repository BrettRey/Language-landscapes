#!/usr/bin/env python3
"""Prepare/check Chapter 4 narration locally. Makes no speech-service calls."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import unicodedata

PROJECT = Path(__file__).resolve().parents[2]
ROOT = PROJECT / "supplements/audio/chapter-04-2026-10"
REVIEW = ROOT / "chapter-04-scripts.md"
SOURCE = PROJECT / "chapters/04 advPs and PPs.tex"
SNAPSHOT = ROOT / "source/chapter-04.tex"
LIMIT = 5000
RESERVE = .15
CALIBRATION = 500


def digest(value):
    return hashlib.sha256(value if isinstance(value, bytes) else value.encode()).hexdigest()


def relative(path):
    return str(path.relative_to(PROJECT))


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def region(text, name, body):
    pattern = rf"<!-- generated:{name} -->\n.*?\n<!-- /generated:{name} -->"
    value, count = re.subn(pattern, lambda _: f"<!-- generated:{name} -->\n\n{body}\n\n<!-- /generated:{name} -->", text, flags=re.S)
    assert count == 1, f"Missing/repeated generated region: {name}"
    return value


def generation_text(text):
    """Keep written notation in the review/transcript; log speech substitutions."""
    changes = []
    substitutions = [
        (r"\bNPs\b", "N-Ps"), (r"\bNP\b", "N-P"),
        (r"\bVPs\b", "V-Ps"), (r"\bVP\b", "V-P"),
        (r"\bPP\b", "P-P"),  # PPs matches the accepted dictionary directly.
        (r"\bCGEL\b", "sea gel"),
        (r"(?<!\w)-ly\b", "L-Y"),
        (r"(?<!\w)-er\b", "E-R"),
        (r"(?<!\w)-est\b", "E-S-T"),
    ]
    for pattern, replacement in substitutions:
        text, count = re.subn(pattern, replacement, text)
        if count:
            changes.append(dict(pattern=pattern, replacement=replacement, occurrences=count))
    return text, changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate without writing")
    args = parser.parse_args()
    state_path = ROOT / "review-state.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    if state.get("status") == "in_review":
        raise SystemExit("Human review is active. Wait for Done Reviewing before reading or regenerating this draft.")
    old_path = ROOT / "manifest.json"
    old = json.loads(old_path.read_text()) if old_path.exists() else {}
    if not args.check and (old.get("takes") or old.get("script_status") == "approved"):
        raise SystemExit("Preserve the approved/generated edition before preparing a revision.")
    assert SOURCE.read_bytes() == SNAPSHOT.read_bytes(), "Source changed; reconcile with frozen snapshot."
    config = json.loads((ROOT / "source-map.json").read_text())
    basis = json.loads((ROOT / "production/budget-basis.json").read_text())
    assert basis["source_sha256"] == digest(SNAPSHOT.read_bytes())
    text = REVIEW.read_text()
    assert text.startswith("# "), "Roughdraft copy must not have opening YAML frontmatter."
    pairs = re.findall(r"<!-- speech:([A-Z][0-9]{2}) -->\n(.*?)\n<!-- /speech -->", text, re.S)
    assert [k for k, _ in pairs] == config["order"], "Missing, repeated, or reordered input."
    headings = dict(re.findall(r"^### ([A-Z][0-9]{2}) · (.+)$", text, re.M))
    assert set(headings) == set(config["order"])
    segments, requests = [], {}
    for key, value in pairs:
        assert value == value.strip() == unicodedata.normalize("NFC", value), key
        assert not re.search(r"\{(?:>>|==|\+\+|--|~~|#)|<!--|[<>\[\]*/]|\\[A-Za-z]|UNKNOWN|REFERENCE|@@", value), key
        submitted, changes = generation_text(value)
        assert 0 < len(submitted) <= LIMIT, (key, len(submitted))
        model = config["model_overrides"].get(key, "eleven_flash_v2")
        rate = basis["multilingual_v2" if model == "eleven_multilingual_v2" else "flash_v2"]["planning_rate"]
        requests[key] = submitted
        segments.append(dict(
            id=key, subject=headings[key], characters=len(submitted), written_characters=len(value),
            words=len(value.split()), sha256=digest(submitted), written_sha256=digest(value),
            input_file=relative(ROOT / "inputs" / f"{key}.txt"), model_id=model,
            pronunciation_substitutions=changes, estimated_first_take_credits=math.ceil(len(submitted) * rate),
        ))
    characters = sum(s["characters"] for s in segments)
    words = sum(s["words"] for s in segments)
    first = sum(s["estimated_first_take_credits"] for s in segments)
    repair = math.ceil(first * RESERVE)
    ceiling = math.ceil((first + repair + CALIBRATION) / 1000) * 1000
    alternative_first = sum(math.ceil(s["characters"] * basis["multilingual_v2"]["planning_rate"]) for s in segments)
    alternative_ceiling = math.ceil((alternative_first * (1 + RESERVE) + CALIBRATION) / 1000) * 1000
    chapter3 = json.loads((PROJECT / "supplements/audio/chapter-03-2026-10/final/track-index.json").read_text())
    chapter3_manifest = json.loads((PROJECT / "supplements/audio/chapter-03-2026-10/manifest.json").read_text())
    prior_pace = chapter3_manifest["spoken_words"] / (chapter3["total_seconds"] / 60)
    minutes = round(words / prior_pace / 5) * 5
    balance = basis["account"]["available_credits"]
    counts = f"""| Item | Estimate |
| --- | ---: |
| Narration sections | {len(segments)} |
| Exact generation-input characters | **{characters:,}** |
| Words in the written narration | {words:,} |
| First takes: Flash v2, with Multilingual v2 for L04 | About {round(first / 100) * 100:,} credits |
| Targeted repair reserve, 15% | About {round(repair / 100) * 100:,} credits |
| Additional calibration allowance | {CALIBRATION:,} credits |
| **Proposed production allowance** | **{ceiling:,} credits** |
| Account balance checked on 3 October | {balance:,} credits |
| Balance after the entire proposed allowance | {balance - ceiling:,} credits |

Estimated listening time is **about {minutes} minutes**, before learner-controlled pauses. This uses the effective pace of the completed Chapter 3 companion; the model choice and longer example lists may change the pace.

The cost calculation uses observed account charges, rounded conservatively to 0.22 credits per character for Flash v2 and 0.441 for Multilingual v2. The Flash basis is four short Chapter 3 repair calls ({basis['flash_v2']['credits']} credits for {basis['flash_v2']['characters']} characters), not a completed chapter trial. Each request is rounded up separately in the estimate. Recheck the account and rate before production. Unused reserves remain unspent.

If the full chapter stays with Multilingual v2, the comparable allowance would be **{alternative_ceiling:,} credits**, including the same calibration allowance and repair fraction. That model does not use the accepted phoneme rules, so recurring pronunciation repairs could change the estimate. The Flash route is proposed to make the dictionary effective from the first take.

Inputs include punctuation, spaces, and internal paragraph breaks, with no final newline. The table counts speech substitutions such as NP → N-P; the review copy and transcript retain standard notation. No input exceeds {LIMIT:,} characters. **The six script corrections are accepted and applied. Continuous-sample acceptance and the proposed production allowance remain separate production decisions.**"""
    coverage = ["| Source lines | Material | Treatment | Input |", "| --- | --- | --- | --- |"]
    line_dispositions = []
    source_lines = SNAPSHOT.read_text().splitlines()
    for row in config["coverage"]:
        assert set(row["ids"]) <= set(config["order"])
        coverage.append(f"| {row['lo']}–{row['hi']} | {row['label']} | {row['treatment']} | {', '.join(row['ids']) or 'Written reference'} |")
        for n in range(row["lo"], row["hi"] + 1):
            line = source_lines[n - 1].strip()
            treatment = "blank" if not line else "inactive comment" if line.startswith("%") else row["treatment"]
            line_dispositions.append(dict(line=n, material=row["label"], disposition=treatment, inputs=row["ids"]))
    assert [d["line"] for d in line_dispositions] == list(range(1, len(source_lines) + 1))
    table = ["| Input | Subject | Submitted characters | Words | Model |", "| --- | --- | ---: | ---: | --- |"]
    table.extend(f"| {s['id']} | {s['subject']} | {s['characters']:,} | {s['words']:,} | {'Multilingual v2' if s['model_id'] == 'eleven_multilingual_v2' else 'Flash v2'} |" for s in segments)
    updated = region(region(region(text, "counts", counts), "coverage", "\n".join(coverage)), "segments", "\n".join(table))
    transcript = "\n\n".join(v for _, v in pairs) + "\n"
    payload = dict(
        source=dict(path=relative(SOURCE), snapshot=relative(SNAPSHOT), sha256=digest(SNAPSHOT.read_bytes()), lines=len(source_lines)),
        review_sha256=digest(updated), source_map_sha256=digest((ROOT / "source-map.json").read_bytes()),
        spoken_words=words, estimated_minutes=minutes, listening_order=config["order"],
        pause_after=config["pause_after"], answer_segments=config["answer_segments"], segments=segments,
        line_dispositions=line_dispositions, open_questions=config["open_questions"],
        resolved_review_points=config.get("resolved_review_points", []),
        script_status=config.get("script_status", "draft_awaiting_review"),
        review_preferences=config["review_preferences"],
    )
    if args.check:
        assert updated == text, "Generated review tables are stale."
        for key, submitted in requests.items():
            assert (ROOT / "inputs" / f"{key}.txt").read_bytes() == submitted.encode(), key
        assert (ROOT / "transcript.txt").read_text() == transcript
        assert all(old[k] == v for k, v in payload.items()), "Manifest and source disagree."
        assert old["budget"]["proposed_ceiling"] == ceiling
        print(f"Verified {len(segments)} inputs, {characters:,} characters, {words:,} words; all {len(source_lines)} source lines; proposed allowance {ceiling:,}.")
        return
    assert REVIEW.read_text() == text, "Review changed during preparation; nothing written."
    for key, submitted in requests.items():
        (ROOT / "inputs" / f"{key}.txt").write_text(submitted)
    (ROOT / "transcript.txt").write_text(transcript)
    REVIEW.write_text(updated)
    payload.update(dict(
        schema_version=1, prepared_at=datetime.now(timezone.utc).isoformat(),
        review_file=relative(REVIEW), production_status="not_started",
        voice_name="Audio textbook Brett", voice_id="YFSTx4cpyCxtRJUfMTo8",
        model_name="Eleven Flash v2", model_id="eleven_flash_v2", model_status="proposed_for_continuous_narration",
        model_overrides=config["model_overrides"],
        settings=dict(speed=1, stability=.5, similarity_boost=.75),
        multilingual_settings=dict(speed=1, stability=.5, similarity_boost=.75, style=0, use_speaker_boost=True),
        output_format="mp3_44100_192",
        budget=dict(status="proposed", generation_authorized=False, exact_input_characters=characters,
                    estimated_first_take_credits=first, repair_fraction=RESERVE, repair_reserve=repair,
                    calibration_allowance=CALIBRATION, proposed_ceiling=ceiling,
                    alternative_multilingual_ceiling=alternative_ceiling, available_credits=balance,
                    account_checked_at=basis["checked_at"], rate_basis=relative(ROOT / "production/budget-basis.json"),
                    max_targeted_repairs_per_defective_passage=2, recheck_account_and_rate_before_generation=True),
        takes=[], reused_audio=[],
    ))
    write_json(old_path, payload)
    print(f"Prepared {len(segments)} inputs, {characters:,} characters, {words:,} words; about {minutes} minutes; proposed allowance {ceiling:,} credits.")


if __name__ == "__main__":
    main()
