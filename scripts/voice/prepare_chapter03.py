#!/usr/bin/env python3
"""Extract and validate Chapter 3 narration inputs locally; never call TTS."""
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
ROOT = PROJECT / "supplements/audio/chapter-03-2026-10"
REVIEW = ROOT / "chapter-03-scripts.md"
SOURCE = PROJECT / "chapters/03 categories and functions.tex"
SNAPSHOT = ROOT / "source/chapter-03.tex"
PRIOR_COST = PROJECT / "supplements/audio/chapter-02-2026-09/production/completion-2026-10/reconciliation.json"
LIMIT = 5000
RESERVE = .15


def digest(value):
    return hashlib.sha256(value if isinstance(value, bytes) else value.encode("utf-8")).hexdigest()


def relative(path):
    return str(path.relative_to(PROJECT))


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def region(text, name, body):
    pattern = rf"<!-- generated:{name} -->\n.*?\n<!-- /generated:{name} -->"
    result, count = re.subn(pattern, lambda _: f"<!-- generated:{name} -->\n\n{body}\n\n<!-- /generated:{name} -->", text, flags=re.S)
    assert count == 1, f"Missing or repeated generated region: {name}"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check without writing")
    args = parser.parse_args()
    state_path = ROOT / "review-state.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    if state.get("status") == "in_review":
        raise SystemExit("Human review is active. Wait for Done Reviewing before reading or regenerating the draft.")
    old_path = ROOT / "manifest.json"
    old = json.loads(old_path.read_text()) if old_path.exists() else {}
    if not args.check and (old.get("takes") or old.get("script_status") == "approved"):
        raise SystemExit("Preserve the approved/generated edition before preparing a revision.")
    assert SOURCE.read_bytes() == SNAPSHOT.read_bytes(), "Source changed: reconcile against the frozen snapshot."
    config = json.loads((ROOT / "source-map.json").read_text())
    text = REVIEW.read_text()
    assert text.startswith("# "), "Do not use opening YAML frontmatter in Roughdraft."
    pairs = re.findall(r"<!-- speech:([A-Z][0-9]{2}) -->\n(.*?)\n<!-- /speech -->", text, flags=re.S)
    assert [k for k, _ in pairs] == config["order"], "Missing, duplicate, or reordered narration input."
    headings = dict(re.findall(r"^### ([A-Z][0-9]{2}) · (.+)$", text, flags=re.M))
    assert set(headings) == set(config["order"])
    for key, value in pairs:
        assert value == value.strip() == unicodedata.normalize("NFC", value), key
        assert 0 < len(value) <= LIMIT, (key, len(value))
        assert not re.search(r"\{(?:>>|==|\+\+|--|~~|#)|<!--|[<>\[\]*/]|\\[A-Za-z]|UNKNOWN|REFERENCE|@@", value), key
    characters = sum(len(v) for _, v in pairs)
    words = sum(len(v.split()) for _, v in pairs)
    cost = json.loads(PRIOR_COST.read_text())
    rate = cost["credits_spent"] / cost["input_characters"]
    first = math.ceil(characters * rate)
    reserve = math.ceil(first * RESERVE)
    ceiling = math.ceil((first + reserve) / 1000) * 1000
    low, high = math.floor(words / 154.6), math.ceil(words / 133.4)
    counts = f"""| Item | Estimate |
| --- | ---: |
| Exact submitted characters across {len(pairs)} inputs | **{characters:,}** |
| Words in those inputs | {words:,} |
| First takes, at the rate observed on 3 October | About {round(first / 100) * 100:,} credits |
| Targeted repair reserve, 15% | About {round(reserve / 100) * 100:,} credits |
| **Proposed production allowance** | **{ceiling:,} credits** |
| Last confirmed account balance, 3 October | {cost['final_balance']:,} credits |
| Balance after spending the entire proposed allowance | {cost['final_balance'] - ceiling:,} credits |

Estimated listening time is **{low}–{high} minutes**, before learner-controlled pauses, using the rates measured in the accepted pilot readings. Lists and letter names can change that estimate.

The cost estimate uses the actual Chapter 2 completion receipts: {cost['credits_spent']:,} credits for {cost['input_characters']:,} submitted characters, or about 0.44 credits per character. It is not a newly confirmed tariff. Check the account and applicable rate before production; stop if the proposed allowance would be exceeded. The 15% reserve is a planning allowance, not a measured failure rate or a target to spend.

Character counts include punctuation, spaces, and internal paragraph breaks. Each input is at most {LIMIT:,} characters and has no added final newline. **Generation is not yet authorized.**"""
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
    segments = [dict(id=k, subject=headings[k], characters=len(v), words=len(v.split()), sha256=digest(v), input_file=relative(ROOT / "inputs" / f"{k}.txt")) for k, v in pairs]
    segment_table = ["| Input | Subject | Characters | Words |", "| --- | --- | ---: | ---: |"]
    segment_table.extend(f"| {s['id']} | {s['subject']} | {s['characters']:,} | {s['words']:,} |" for s in segments)
    updated = region(region(region(text, "counts", counts), "coverage", "\n".join(coverage)), "segments", "\n".join(segment_table))
    if args.check:
        assert updated == text, "Generated review tables are stale."
        for k, v in pairs:
            assert (ROOT / "inputs" / f"{k}.txt").read_bytes() == v.encode("utf-8"), k
        assert (ROOT / "transcript.txt").read_text() == "\n\n".join(v for _, v in pairs) + "\n"
        assert old["review_sha256"] == digest(text)
        assert old["segments"] == segments
        print(f"Verified {len(pairs)} inputs, {characters:,} characters, {words:,} words, all {len(source_lines)} source lines; proposed allowance {ceiling:,}.")
        return
    assert REVIEW.read_text() == text, "Review changed during preparation; nothing written."
    for k, v in pairs:
        (ROOT / "inputs" / f"{k}.txt").write_text(v)
    (ROOT / "transcript.txt").write_text("\n\n".join(v for _, v in pairs) + "\n")
    REVIEW.write_text(updated)
    manifest = dict(
        schema_version=1, prepared_at=datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        review_file=relative(REVIEW), review_sha256=digest(updated),
        script_status="review_revisions_applied" if (ROOT / "review-responses.json").exists() else "draft_awaiting_review",
        review_responses_file=relative(ROOT / "review-responses.json") if (ROOT / "review-responses.json").exists() else None,
        source=dict(path=relative(SOURCE), snapshot=relative(SNAPSHOT), sha256=digest(SNAPSHOT.read_bytes()), lines=len(source_lines)),
        voice_name="Audio textbook Brett", voice_id="YFSTx4cpyCxtRJUfMTo8", model_name="Eleven Multilingual v2", model_id="eleven_multilingual_v2",
        settings=dict(speed=1, stability=.5, similarity=.75, style=0, speaker_boost=True), output_format="mp3_44100_192",
        budget=dict(status="proposed", generation_authorized=False, exact_input_characters=characters, estimated_first_take_credits=first,
                    observed_rate_credits_per_character=rate, rate_basis=relative(PRIOR_COST), repair_fraction=RESERVE, repair_reserve=reserve,
                    proposed_ceiling=ceiling, last_verified_account_balance=cost["final_balance"], balance_verified_on="2026-10-03",
                    max_targeted_repairs_per_defective_passage=2, recheck_account_and_rate_before_generation=True),
        spoken_words=words, estimated_minutes=[low, high], duration_basis="Accepted pilot readings: 133.4–154.6 words per minute",
        listening_order=config["order"], pause_after=config["pause_after"], answer_segments=config["answer_segments"],
        segments=segments, line_dispositions=line_dispositions, open_questions=config["open_questions"],
        resolved_source_questions=config.get("resolved_source_questions", []), review_preferences=config.get("review_preferences", {}),
        takes=[], reused_audio=[], production_status="not_started")
    write_json(ROOT / "manifest.json", manifest)
    print(f"Prepared {len(pairs)} inputs, {characters:,} characters, {words:,} words; {low}–{high} minutes; proposed allowance {ceiling:,} credits.")


if __name__ == "__main__":
    main()
