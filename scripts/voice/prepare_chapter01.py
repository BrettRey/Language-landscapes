#!/usr/bin/env python3
"""Prepare exact local Chapter 1 draft inputs and their review manifest.

This does not call a speech service. Do not run while Roughdraft is reviewing
the document: review-state.json prevents accidental regeneration during review.
"""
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
ROOT = PROJECT / "supplements/audio/chapter-01-2026-09"
REVIEW = ROOT / "chapter-01-scripts.md"
SOURCE = PROJECT / "chapters/01 key concepts.tex"
SNAPSHOT = ROOT / "source/chapter-01.tex"
PILOT = PROJECT / "supplements/audio/pilot-2026-09"
NICER_CUE = r"\n\n NICER\n\n"
LIMIT = 5000
RESERVE_RATE = .15

RANGES = {
    "H01": [(1, 1), (10, 21)], "I01": [(23, 29)], "I02": [(31, 33)],
    "P01": [(118, 127)], "P02": [(129, 145)], "P03": [(147, 157)],
    "N01": [(159, 159), (170, 185)], "N02": [(187, 192)],
    "N03": [(195, 200)], "N04": [(202, 206)], "N05": [(208, 209)],
    "N06": [(211, 216)], "N07": [(218, 219)], "N08": [(221, 225)],
    "N09": [(227, 262)], "N10": [(228, 231), (234, 260)],
    "N11": [(266, 269)], "N12": [(267, 269)],
    "K01": [(273, 277)], "K02": [(279, 284)], "K03": [(285, 287)],
    "K04": [(290, 300)], "K05": [(302, 312)], "K06": [(314, 320)],
    "K07": [(322, 349)],
    "V01": [(351, 376)], "V02": [(376, 391)], "V03": [(393, 402)],
    "V04": [(404, 405), (409, 423)], "V05": [(405, 407), (424, 424)],
    "V06": [(428, 442)], "V07": [(442, 448)], "V08": [(450, 451)],
    "V09": [(453, 455)], "V10": [(457, 465)],
    "S01": [(505, 518)], "Q01": [(519, 535)], "Q02": [(537, 559)],
    "Q03": [(561, 573)],
}
# Inclusive ranges partition every source line. Blank and commented lines
# receive a more specific disposition when the line-level record is written.
COVERAGE = [
    (1, 3, "Chapter title", "adapted", ["H01"]),
    (4, 9, "Kazim Ali epigraph", "written reference", []),
    (10, 22, "Learning objectives", "adapted", ["H01"]),
    (23, 34, "Earlier introduction", "adapted", ["I01", "I02"]),
    (35, 117, "Soup, definitions, card task, first quiz and answers", "reuse", ["Reading A"]),
    (118, 158, "Everyday and technical phrases", "adapted", ["P01", "P02", "P03"]),
    (159, 169, "Noun-section heading; inactive figure code", "heading / inactive source", ["N01"]),
    (170, 186, "Noun properties and substantive footnotes", "adapted", ["N01"]),
    (187, 194, "Directions of claims and corpus figures", "adapted", ["N02"]),
    (195, 207, "Denotation, countability, plural and simple-NP examples", "adapted", ["N03", "N04"]),
    (208, 217, "Modifiers, subjects and possessive examples", "adapted", ["N05", "N06"]),
    (218, 226, "More and less prototypical nouns", "adapted", ["N07", "N08"]),
    (227, 265, "Six noun questions and supplied key", "adapted", ["N09", "N10"]),
    (266, 272, "Find the nouns: passage and supplied key", "adapted", ["N11", "N12"]),
    (273, 289, "Countability test, dictionary definition and counter-examples", "adapted", ["K01", "K02", "K03"]),
    (290, 301, "Tea, cookies and determiners", "adapted", ["K04"]),
    (302, 313, "Cross-language comparison and the two senses of countable", "adapted", ["K05"]),
    (314, 321, "Allen's example; rice and seeds", "adapted + full written quotation", ["K06"]),
    (322, 350, "All 21 countability practice items", "adapted; no supplied key", ["K07"]),
    (351, 392, "Noun/verb contexts and verb properties", "adapted", ["V01", "V02"]),
    (393, 403, "What verbs denote", "adapted", ["V03"]),
    (404, 427, "Past forms, exceptions and word families", "adapted", ["V04", "V05"]),
    (428, 449, "Other forms, exceptions and modifiers", "adapted", ["V06", "V07"]),
    (450, 456, "Heads of verb phrases and clauses", "adapted", ["V08", "V09"]),
    (457, 466, "Agreement examples", "adapted", ["V10"]),
    (467, 504, "Complete auxiliary-verbs subsection", "reuse", ["Reading B"]),
    (505, 518, "Chapter summary", "adapted", ["S01"]),
    (519, 536, "Nine short-answer questions", "adapted", ["Q01"]),
    (537, 560, "Nine supplied answers", "adapted", ["Q02"]),
    (561, 573, "Four discussion questions", "adapted; no supplied key", ["Q03"]),
]
PAUSE_AFTER = ["N07", "N08", "N09", "N11", "K02", "K07", "V04", "V06", "Q01", "Q03"]
ANSWERS = {"N09": "N10", "N11": "N12", "K02": "K03", "V04": "V05", "V06": "V07", "Q01": "Q02"}


def digest(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode("utf-8")).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def relative(path):
    return str(path.relative_to(PROJECT))


def replace_region(text, name, body):
    pattern = rf"<!-- generated:{name} -->\n.*?\n<!-- /generated:{name} -->"
    updated, n = re.subn(pattern, lambda _: f"<!-- generated:{name} -->\n\n{body}\n\n<!-- /generated:{name} -->",
                         text, flags=re.S)
    assert n == 1, f"Missing or repeated {name} region"
    return updated


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Read-only checks of existing draft exports")
    args = parser.parse_args()
    state_path = ROOT / "review-state.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    if state.get("status") == "in_review":
        raise SystemExit("The file is under human review. Wait for Done Reviewing before reading or regenerating it.")
    prior_path = ROOT / "manifest.json"
    prior = json.loads(prior_path.read_text()) if prior_path.exists() else {}
    if not args.check and (prior.get("takes") or prior.get("script_status") == "approved"):
        raise SystemExit("An approved/generated version exists; preserve it before preparing a revision.")
    assert SOURCE.read_bytes() == SNAPSHOT.read_bytes(), "The chapter changed; inspect source differences."
    source = SNAPSHOT.read_text()
    lines = source.splitlines(keepends=True)
    text = REVIEW.read_text()
    assert text.startswith("# "), "Roughdraft review files must not begin with YAML frontmatter."
    assert "@@" not in text, "Resolve preparation placeholders."
    pairs = re.findall(r"<!-- speech:([A-Z][0-9]{2}) -->\n(.*?)\n<!-- /speech -->", text, re.S)
    assert [k for k, _ in pairs] == list(RANGES), "Inputs missing, repeated, or reordered"
    headings = dict(re.findall(r"^### ([A-Z][0-9]{2}) · (.+)$", text, re.M))
    output, readable = {}, dict(pairs)
    for key, value in pairs:
        assert value == value.strip() and value == unicodedata.normalize("NFC", value), key
        assert not re.search(r"\{(?:>>|==|\+\+|--|~~|#)|<!--|[<>]|\\[A-Za-z]", value), key
        submitted = value.replace("NICER", NICER_CUE) if key in ("Q02", "Q03") else value
        assert 0 < len(submitted) <= LIMIT, (key, len(submitted))
        output[key] = submitted

    pilot = json.loads((PILOT / "manifest.json").read_text())
    accepted_source = next(s for s in pilot["sources"] if s["path"] == relative(SOURCE))
    for lo, hi in ((35, 116), (467, 503)):
        old = next(x for x in accepted_source["excerpts"] if (x["first_line"], x["last_line"]) == (lo, hi))
        assert old["text"] == "".join(lines[lo - 1:hi]), "Reused source range changed"
    reuse = []
    for letter in ("a", "b"):
        wav = PILOT / f"final/reading-{letter}.wav"
        transcript = wav.with_suffix(".txt")
        expected = pilot["assembly"]["outputs"][wav.name]
        assert digest(wav.read_bytes()) == expected["sha256"]
        reuse.append({
            "id": f"Reading {letter.upper()}", "audio": relative(wav),
            "sha256": expected["sha256"], "transcript": relative(transcript),
            "transcript_sha256": digest(transcript.read_bytes()),
            "seconds": expected["duration_seconds"], "words": len(transcript.read_text().split()),
            "new_credits": 0, "status": "accepted_by_Brett",
        })
    original_nicer = (PILOT / "production/reading-b.txt").read_text()
    assert original_nicer.count(NICER_CUE) == 2, "Verify the accepted NICER cue before copying it."

    characters = sum(len(s) for s in output.values())
    readable_chars = sum(len(s) for s in readable.values())
    words = sum(len(s.split()) for s in readable.values())
    reserve = math.ceil(characters * RESERVE_RATE)
    ceiling = math.ceil((characters + reserve) / 1000) * 1000
    allowance_status = "approved" if prior.get("budget", {}).get("generation_authorized") else "proposed"
    rates = [x["words"] * 60 / x["seconds"] for x in reuse]
    new_minutes = [words / max(rates), words / min(rates)]
    reused_minutes = sum(x["seconds"] for x in reuse) / 60
    full_minutes = [m + reused_minutes for m in new_minutes]
    budget_lines = [
        "| Item | Credits |", "| --- | ---: |",
        f"| New readable spoken text ({len(output)} inputs) | {readable_chars:,} |",
        f"| Accepted NICER cue in Q02 and Q03 | {characters - readable_chars:,} |",
        f"| **First takes: exact submitted-character count** | **{characters:,}** |",
        f"| Targeted repair reserve (15%, rounded up) | {reserve:,} |",
        f"| Rounding margin within the {allowance_status} ceiling | {ceiling - characters - reserve:,} |",
        "| Reuse accepted Readings A and B; local assembly | 0 |",
        f"| **{allowance_status.capitalize()} additional production ceiling** | **{ceiling:,}** |",
        "",
        f"The new scripts contain **{words:,} words**. At the word rates measured in the two accepted "
        f"readings, they would run approximately **{round(new_minutes[0])}–{round(new_minutes[1])} minutes**. "
        f"Including the existing 13:17 of audio, the chapter would be about "
        f"**{round(full_minutes[0])}–{round(full_minutes[1])} minutes**, before learner-controlled pauses. "
        "Lists, French pronunciation, and final pauses may change that estimate.",
        "",
        "Counts include punctuation, whitespace, internal paragraph breaks, and literal production cues. "
        "Files have no added final newline. The 15% reserve is a planning allowance for the new material, "
        "not a measured failure rate or a target to spend.",
        "",
        "| Input | Subject | Submitted characters | Spoken words |", "| --- | --- | ---: | ---: |",
    ]
    budget_lines.extend(f"| {k} | {headings[k]} | {len(output[k]):,} | {len(readable[k].split()):,} |" for k in output)
    table = ["| Source lines | Material | Treatment | Input / reused audio |", "| --- | --- | --- | --- |"]
    covered = []
    for lo, hi, label, disposition, ids in COVERAGE:
        table.append(f"| {lo}–{hi} | {label} | {disposition} | {', '.join(ids) or 'Written reference below'} |")
        for line_no in range(lo, hi + 1):
            content = lines[line_no - 1].strip()
            specific = "blank" if not content else "inactive comment" if content.startswith("%") else disposition
            covered.append({"line": line_no, "block": label, "disposition": specific, "inputs": ids})
    assert [x["line"] for x in covered] == list(range(1, len(lines) + 1))
    text = replace_region(text, "counts", "\n".join(budget_lines))
    text = replace_region(text, "coverage", "\n".join(table))
    clean = "\n\n".join(readable.values()) + "\n"
    if args.check:
        assert REVIEW.read_text() == text, "Count or coverage table is stale."
        for key, value in output.items():
            assert (ROOT / "inputs" / f"{key}.txt").read_bytes() == value.encode("utf-8"), key
        assert (ROOT / "new-material-transcript.txt").read_text() == clean
        assert prior["review_sha256"] == digest(text)
        print(f"Verified {len(output)} exact inputs; {characters:,} characters; every source line accounted for.")
        return

    REVIEW.write_text(text)
    (ROOT / "inputs").mkdir(exist_ok=True)
    for key, value in output.items():
        (ROOT / "inputs" / f"{key}.txt").write_bytes(value.encode("utf-8"))
    (ROOT / "new-material-transcript.txt").write_text(clean)
    write_json(ROOT / "source/line-dispositions.json", covered)
    sequence = list(output)
    sequence.insert(sequence.index("P01"), "Reading A")
    sequence.insert(sequence.index("S01"), "Reading B")
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    manifest = {
        "schema_version": 1, "prepared_at": now, "review_file": relative(REVIEW),
        "review_sha256": digest(text), "script_status": "pending_review",
        "source": {"path": relative(SOURCE), "snapshot": relative(SNAPSHOT),
                   "sha256": digest(SOURCE.read_bytes()), "lines": len(lines)},
        "voice_name": pilot["voice_name"], "model_name": pilot["model_name"],
        "settings": pilot["voice_selection"]["settings"],
        "budget": {
            "status": "proposed", "generation_authorized": False,
            "rate_credits_per_character": 1, "rate_url": "https://elevenlabs.io/pricing",
            "rate_checked_date": "2026-09-07", "composer_quote": "Not yet observed",
            "current_account_balance": "Not verified after the video trial",
            "new_readable_characters": readable_chars, "production_cue_characters": characters - readable_chars,
            "first_take_credits": characters, "repair_fraction": RESERVE_RATE,
            "repair_reserve": reserve, "proposed_additional_ceiling": ceiling, "spent": 0,
            "max_targeted_repairs_per_defective_passage": 2,
        },
        "new_spoken_words": words, "estimated_new_minutes": [round(x, 1) for x in new_minutes],
        "estimated_complete_minutes": [round(x, 1) for x in full_minutes],
        "duration_basis": "Observed word rates in accepted Readings A and B, excluding learner-controlled pauses",
        "reused_audio": reuse, "listening_order": sequence,
        "pause_after": PAUSE_AFTER, "answer_segments": ANSWERS,
        "production_transform": {"Q02": {"NICER": NICER_CUE}, "Q03": {"NICER": NICER_CUE}},
        "segments": [
            {"id": k, "title": headings[k], "input": relative(ROOT / "inputs" / f"{k}.txt"),
             "characters": len(output[k]), "words": len(readable[k].split()),
             "input_sha256": digest(output[k]), "readable_sha256": digest(readable[k]),
             "source_ranges": [
                 {"first_line": lo, "last_line": hi, "source_excerpt": "".join(lines[lo - 1:hi])}
                 for lo, hi in RANGES[k]],
             "script_status": "pending_review", "audio_status": "not_generated"}
            for k in output
        ],
        "written_only": ["Opening epigraph", "Full Allen quotation (its example is paraphrased in speech)",
                         "Source apparatus, exact notation, and typography"],
        "proposed_clarifications": ["c1: dependent optionality", "c2: VP span includes is", "c3: Allen paraphrase"],
        "takes": [],
    }
    write_json(prior_path, manifest)
    print(f"Prepared {len(output)} local draft inputs: {characters:,} first-take credits; proposed ceiling {ceiling:,}.")
    print(f"New speech about {round(new_minutes[0])}–{round(new_minutes[1])} min; complete chapter about "
          f"{round(full_minutes[0])}–{round(full_minutes[1])} min. No speech service called.")


if __name__ == "__main__":
    main()
