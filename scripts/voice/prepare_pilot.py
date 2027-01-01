#!/usr/bin/env python3
"""Prepare the September 2026 audio pilot's exact inputs and source manifest.

Run only while the review file is available for editing. This script refreshes
its count table and writes local draft inputs; it never calls a speech service.
"""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT / "supplements/audio/pilot-2026-09"
REVIEW = PILOT / "pilot-scripts.md"
LIMIT = 5000
CEILING = 25000
REPAIRS = 7000
EXPECTED = [f"A{i:02}" for i in range(1, 10)] + ["B01", "B02", "B03", "C01"]
SOURCES = {
    "chapters/01 key concepts.tex": [(35, 116), (467, 503)],
    "chapters/03 categories and functions.tex": [(505, 513)],
    "chapters/07 the sound system.tex": [(430, 435), (457, 462)],
    "localbibliography.bib": [(294, 303), (713, 721)],
}
SEGMENT_SOURCES = {
    "A01": [("chapters/01 key concepts.tex", 35, 39)],
    "A02": [("chapters/01 key concepts.tex", 41, 47)],
    "A03": [("chapters/01 key concepts.tex", 49, 51)],
    "A04": [("chapters/01 key concepts.tex", 53, 57)],
    "A05": [("chapters/01 key concepts.tex", 59, 66)],
    "A06": [("chapters/01 key concepts.tex", 67, 73)],
    "A07": [("chapters/01 key concepts.tex", 77, 94)],
    "A08": [("chapters/01 key concepts.tex", 98, 106)],
    "A09": [("chapters/01 key concepts.tex", 108, 116)],
    "B01": [
        ("chapters/01 key concepts.tex", 467, 478),
        ("chapters/01 key concepts.tex", 483, 484),
    ],
    "B02": [("chapters/01 key concepts.tex", 479, 480)],
    "B03": [("chapters/01 key concepts.tex", 485, 503)],
    "C01": [
        ("chapters/01 key concepts.tex", 35, 39),
        ("chapters/01 key concepts.tex", 476, 478),
        ("chapters/03 categories and functions.tex", 505, 513),
        ("chapters/07 the sound system.tex", 430, 435),
        ("chapters/07 the sound system.tex", 457, 462),
    ],
}


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main():
    review = REVIEW.read_text(encoding="utf-8")
    pairs = re.findall(
        r"<!-- speech:([A-Z][0-9]{2}) -->\n(.*?)\n<!-- /speech -->", review, re.S
    )
    if [key for key, _ in pairs] != EXPECTED:
        raise SystemExit("Speech segments missing, duplicated, or out of order.")
    blocks = dict(pairs)
    for key, value in pairs:
        if not 0 < len(value) <= LIMIT:
            raise SystemExit(f"{key}: {len(value)} characters exceeds the input limit.")
        if value != value.strip():
            raise SystemExit(f"{key}: remove outer whitespace to make counts unambiguous.")
        if re.search(r"\{(?:>>|==|\+\+|--|~~|#)|<!--|[<>]|\\[A-Za-z]", value):
            raise SystemExit(f"{key}: resolve review/markup content before extracting speech.")
    if not blocks["C01"].startswith(blocks["A01"] + "\n\n"):
        raise SystemExit("Calibration no longer contains the exact reusable A01 opening.")

    a = sum(len(v) for k, v in pairs if k.startswith("A"))
    b = sum(len(v) for k, v in pairs if k.startswith("B"))
    c = len(blocks["C01"])
    maximum = a + b + 3 * c + REPAIRS
    if a + b > 12000 or 3 * c > 6000 or maximum > CEILING:
        raise SystemExit("Draft exceeds an approved pilot-stage allocation.")

    prior_path = PILOT / "manifest.json"
    prior = json.loads(prior_path.read_text()) if prior_path.exists() else {}
    if prior.get("takes") or prior.get("script_status") == "approved":
        raise SystemExit("Existing approved/generated pilot: preserve its manifest before revising.")

    sources = []
    for filename, ranges in SOURCES.items():
        source = (ROOT / filename).read_text(encoding="utf-8")
        lines = source.splitlines(keepends=True)
        sources.append({
            "path": filename,
            "sha256": sha(source),
            "excerpts": [
                {"first_line": lo, "last_line": hi, "text": "".join(lines[lo - 1:hi])}
                for lo, hi in ranges
            ],
        })
    prior_sources = {s["path"]: s["sha256"] for s in prior.get("sources", [])}
    if any(prior_sources.get(s["path"], s["sha256"]) != s["sha256"] for s in sources):
        raise SystemExit("A source changed. Compare the saved excerpts before replacing the manifest.")

    summary = [
        "| Material | Characters / credits at 1 credit per character |",
        "|---|---:|",
        f"| Calibration C01, one configuration | {c:,} |",
        f"| Two calibration configurations | {2*c:,} |",
        f"| Optional third configuration | {c:,} |",
        f"| Reading A, A01–A09 | {a:,} |",
        f"| Reading B, B01–B03 | {b:,} |",
        f"| Targeted repair reserve | {REPAIRS:,} |",
        f"| **Maximum scheduled, including the optional third configuration** | **{maximum:,}** |",
        f"| Approved ceiling | {CEILING:,} |",
        "",
        f"Two calibration takes plus both readings cost **{a+b+2*c:,} credits before repairs**. "
        f"Reusing A01 saves **{len(blocks['A01']):,} credits**. "
        f"The schedule leaves **{CEILING-maximum:,} credits unallocated** within the ceiling; "
        "they are not an invitation to add iterations.",
        "",
        "| Input | Characters | Words (whitespace count) |",
        "|---|---:|---:|",
    ]
    summary.extend(f"| {k} | {len(v):,} | {len(v.split()):,} |" for k, v in pairs)
    word_count = sum(len(v.split()) for k, v in pairs if k[0] in "AB")
    summary.extend([
        "",
        f"The two readings total **{word_count:,} words**, approximately "
        f"**{word_count/155:.0f}–{word_count/135:.0f} minutes** at 135–155 words per minute, "
        "excluding learner-controlled pauses. Every input is below 5,000 characters. "
        "Counts include punctuation and internal line breaks; exported inputs have no added final newline.",
    ])
    pattern = r"<!-- generated:counts -->\n.*?\n<!-- /generated:counts -->"
    replacement = "<!-- generated:counts -->\n" + "\n".join(summary) + "\n<!-- /generated:counts -->"
    review, replacements = re.subn(pattern, lambda _: replacement, review, flags=re.S)
    if replacements != 1:
        raise SystemExit("The review file must have exactly one count-table placeholder.")
    REVIEW.write_text(review, encoding="utf-8")

    inputs = PILOT / "inputs"
    inputs.mkdir(exist_ok=True)
    segments = []
    for key, value in pairs:
        target = inputs / f"{key}.txt"
        target.write_bytes(value.encode("utf-8"))
        segments.append({
            "id": key,
            "input": str(target.relative_to(ROOT)),
            "characters": len(value),
            "words": len(value.split()),
            "sha256": sha(value),
            "source_ranges": [
                {"path": f, "first_line": lo, "last_line": hi}
                for f, lo, hi in SEGMENT_SOURCES[key]
            ],
            "script_status": "pending_review",
            "audio_status": "not_generated",
        })
    manifest = {
        "schema_version": 1,
        "prepared_at": datetime.now(timezone.utc).isoformat(),
        "review_file": str(REVIEW.relative_to(ROOT)),
        "review_sha256": sha(review),
        "script_status": "pending_review",
        "voice_name": "Audio textbook Brett",
        "model_name": "Eleven Multilingual v2",
        "control_settings": {
            "speed": 1.0, "stability": 0.5, "similarity": 0.75,
            "style": 0.0, "speaker_boost": True,
        },
        "pronunciation_dictionary": None,
        "budget": {
            "approved_audio_ceiling": CEILING,
            "credit_rate_assumption": 1,
            "live_generation_quote_status": "verify_before_generation",
            "calibration_configurations_max": 3,
            "targeted_repairs_per_passage_max": 2,
            "repair_reserve": REPAIRS,
            "scheduled_max_before_reuse": maximum,
            "reusable_opening_characters": len(blocks["A01"]),
            "credits_spent": 0,
        },
        "playlists": {
            "reading_a": [k for k in blocks if k.startswith("A")],
            "reading_b": [k for k in blocks if k.startswith("B")],
            "calibration": ["C01"],
        },
        "pause_after": ["A03", "A05", "A06", "A08"],
        "sources": sources,
        "segments": segments,
        "takes": [],
    }
    prior_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(f"Prepared {len(segments)} draft inputs; {word_count} release words; maximum {maximum} credits.")
    print("Scripts await review. No speech service called.")


if __name__ == "__main__":
    main()
