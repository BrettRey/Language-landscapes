#!/usr/bin/env python3
"""Prepare the approved Chapter 1 lesson from accepted audio and local alignment.

Run from any directory. Requires Python, numpy, Pillow, ffmpeg, and ffprobe.
The cached Whisper alignment supplies timing only; the accepted transcript
supplies every caption word.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import re
import subprocess
import textwrap
import wave
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
ROOT = PROJECT / "supplements/video/pilot-2026-09"
AUDIO = PROJECT / "supplements/audio/pilot-2026-09/final/reading-a.wav"
TEXT = AUDIO.with_suffix(".txt")
FINAL = ROOT / "final"
BUILD = ROOT / "build"
ALIGNMENT = ROOT / "evidence/source-alignment/reading-a.json"
STEM = "what-makes-soup-soup"
INTRO = 0.5
OUTRO = 3.0
# The final /ts/ release ends by video 323.65. Fade only the following quiet
# gap, then replace the unwanted intake of breath with silence. Preserve the
# established video/caption timeline and the full closing-card hold.
ENDING_FADE_SOURCE = (514.60, 514.64)
# Boundaries are in quiet gaps in the accepted master, checked locally.
SELECTIONS = [
    ("soup-and-definitions", "And we'll start", "Nouns can be action words too.",
     13.8, 241.32),
    ("counter-examples", "Our goal is not only", "can be verbs.",
     322.3, 383.02),
    ("teaching-purpose", "As language teachers", "for you and for your students.",
     479.58, 515.50),
]


def norm(text: str) -> str:
    return "".join(c for c in text.casefold() if c.isalnum())


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def asr_words(data):
    words = []
    for segment in data["transcription"]:
        current = None
        for token in segment["tokens"]:
            if token["id"] >= 50256:
                continue
            t = token["text"]
            if t[:1].isspace() or current is None:
                if current and norm(current["text"]):
                    words.append(current)
                current = {"text": t.strip(), "start": None, "end": None}
            else:
                current["text"] += t
            if norm(t):
                if current["start"] is None:
                    current["start"] = token["offsets"]["from"] / 1000
                current["end"] = token["offsets"]["to"] / 1000
        if current and norm(current["text"]):
            words.append(current)
    return words


def align_words(accepted, recognized):
    a = [norm(w) for w in accepted]
    b = [norm(w["text"]) for w in recognized]
    matcher = difflib.SequenceMatcher(None, a, b, autojunk=False)
    result = [None] * len(a)
    differences = []
    for tag, i, j, k, l in matcher.get_opcodes():
        if tag == "equal":
            for ai, bi in zip(range(i, j), range(k, l)):
                result[ai] = {
                    "text": accepted[ai],
                    "source_start": recognized[bi]["start"],
                    "source_end": recognized[bi]["end"],
                    "timing": "matched",
                }
        elif tag in ("replace", "delete"):
            start = recognized[k]["start"] if k < l else (
                recognized[k - 1]["end"] if k else 0)
            end = recognized[l - 1]["end"] if k < l else (
                recognized[k]["start"] if k < len(b) else start + 0.3)
            end = max(end, start + 0.04 * (j - i))
            weights = [max(1, len(norm(w))) for w in accepted[i:j]]
            total = sum(weights)
            cursor = start
            for ai, weight in zip(range(i, j), weights):
                nxt = cursor + (end - start) * weight / total
                result[ai] = {"text": accepted[ai],
                              "source_start": cursor, "source_end": nxt,
                              "timing": "interpolated"}
                cursor = nxt
            differences.append({"kind": tag, "accepted": " ".join(accepted[i:j]),
                                "asr": " ".join(w["text"] for w in recognized[k:l]),
                                "source_start": start, "source_end": end})
        else:
            differences.append({"kind": tag, "accepted": "",
                                "asr": " ".join(w["text"] for w in recognized[k:l]),
                                "source_start": recognized[k]["start"],
                                "source_end": recognized[l - 1]["end"]})
    assert all(w is not None for w in result)
    return result, matcher.ratio(), differences


def timecode(seconds, separator=","):
    ms = round(seconds * 1000)
    hours, ms = divmod(ms, 3600000)
    minutes, ms = divmod(ms, 60000)
    whole, ms = divmod(ms, 1000)
    return f"{hours:02}:{minutes:02}:{whole:02}{separator}{ms:03}"


def make_captions(words):
    groups, group = [], []
    for index, word in enumerate(words):
        proposed = group + [word]
        long_text = len(" ".join(w["text"] for w in proposed)) > 78
        long_time = group and word["end"] - group[0]["start"] > 6
        gap = group and word["start"] - group[-1]["end"] > 0.65
        if group and (long_text or long_time or gap):
            groups.append(group)
            group = []
        group.append(word)
        text = " ".join(w["text"] for w in group)
        if (re.search(r'[.!?][”"]?$', word["text"]) and len(text) >= 28):
            groups.append(group)
            group = []
    if group:
        groups.append(group)
    cues = []
    for index, group in enumerate(groups):
        start = max(0, group[0]["start"] - 0.035)
        next_start = (groups[index + 1][0]["start"] - 0.05
                      if index + 1 < len(groups) else group[-1]["end"] + 0.5)
        end = min(max(group[-1]["end"] + 0.12, start + 0.85), next_start)
        end = max(end, start + 0.08)
        text = " ".join(w["text"] for w in group)
        lines = textwrap.wrap(text, width=44, break_long_words=False,
                              break_on_hyphens=False)
        assert len(lines) <= 2, text
        cues.append({"start": round(start, 3), "end": round(end, 3),
                     "text": "\n".join(lines)})
    return cues


def main():
    for p in (BUILD, FINAL):
        p.mkdir(parents=True, exist_ok=True)
    accepted = TEXT.read_text().strip()
    spans = list(re.finditer(r"\S+", accepted))
    all_words = [m.group() for m in spans]
    recognized = asr_words(json.loads(ALIGNMENT.read_text()))
    timed, ratio, differences = align_words(all_words, recognized)
    assert ratio > 0.94, f"Alignment needs investigation: {ratio:.3f}"
    with wave.open(str(AUDIO), "rb") as wav:
        assert wav.getnchannels() == 1 and wav.getsampwidth() == 2
        sr = wav.getframerate()
        source = np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2")
    pieces = [np.zeros(round(INTRO * sr), dtype="<i2")]
    selected_words, selected_texts, source_map = [], [], []
    cursor = INTRO
    search_from = 0
    for sid, first, last, source_in, source_out in SELECTIONS:
        char_start = accepted.index(first, search_from)
        char_end = accepted.index(last, char_start) + len(last)
        search_from = char_end
        indices = [i for i, m in enumerate(spans)
                   if char_start <= m.start() and m.end() <= char_end]
        transcript = accepted[char_start:char_end]
        selected_texts.append(transcript)
        data = source[round(source_in * sr):round(source_out * sr)].copy()
        fade = round(0.005 * sr)
        data[:fade] = np.rint(data[:fade] * np.linspace(0, 1, fade)).astype("<i2")
        data[-fade:] = np.rint(data[-fade:] * np.linspace(1, 0, fade)).astype("<i2")
        if sid == "teaching-purpose":
            fade_start, silent_from = [round((t - source_in) * sr) for t in ENDING_FADE_SOURCE]
            assert 0 < fade_start < silent_from < len(data)
            data[fade_start:silent_from] = np.rint(
                data[fade_start:silent_from] * np.linspace(1, 0, silent_from - fade_start)
            ).astype("<i2")
            data[silent_from:] = 0
        pieces.append(data)
        duration = len(data) / sr
        for i in indices:
            w = dict(timed[i])
            w["start"] = max(cursor, cursor + w["source_start"] - source_in)
            w["end"] = min(cursor + duration, cursor + w["source_end"] - source_in)
            assert w["end"] >= w["start"], w
            w["selection"] = sid
            selected_words.append(w)
        source_map.append({"id": sid, "source_in": source_in, "source_out": source_out,
                           "video_in": round(cursor, 6),
                           "video_out": round(cursor + duration, 6),
                           "first_words": first, "last_words": last})
        cursor += duration
    pieces.append(np.zeros(round(OUTRO * sr), dtype="<i2"))
    audio = np.concatenate(pieces)
    duration = len(audio) / sr
    with wave.open(str(FINAL / f"{STEM}.wav"), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sr)
        wav.writeframes(audio.tobytes())
    transcript = "\n\n".join(selected_texts) + "\n"
    (FINAL / f"{STEM}.txt").write_text(transcript)
    cues = make_captions(selected_words)
    assert [norm(w) for w in " ".join(c["text"] for c in cues).split()] == [
        norm(w) for w in transcript.split()]
    for a, b in zip(cues, cues[1:]):
        assert a["end"] <= b["start"] + 0.001
    (FINAL / f"{STEM}.srt").write_text("\n\n".join(
        f"{i}\n{timecode(c['start'])} --> {timecode(c['end'])}\n{c['text']}"
        for i, c in enumerate(cues, 1)) + "\n")
    (FINAL / f"{STEM}.vtt").write_text("WEBVTT\n\n" + "\n\n".join(
        f"{timecode(c['start'], '.')} --> {timecode(c['end'], '.')}\n{c['text']}"
        for c in cues) + "\n")
    write_json(BUILD / "timed-words.json", selected_words)
    write_json(BUILD / "captions.json", cues)
    selected_differences = [d for d in differences if any(
        d["source_start"] <= out and d["source_end"] >= start
        for _, _, _, start, out in SELECTIONS)]
    write_json(ROOT / "evidence/source-alignment/alignment-check.json",
               {"match_ratio": ratio, "selected_differences": selected_differences,
                "caption_content": "All words taken from the accepted transcript.",
                "selected_word_count": len(selected_words), "caption_count": len(cues)})
    manifest = {
        "title": "What makes soup soup?", "author": "Brett Reynolds",
        "route": "Accepted narration with locally rendered teaching graphics",
        "status": "audio_and_captions_prepared",
        "further_generation_credits": 0,
        "source_audio": str(AUDIO.relative_to(PROJECT)), "source_sha256": sha(AUDIO),
        "source_transcript": str(TEXT.relative_to(PROJECT)),
        "source_map": source_map, "intro_silence": INTRO, "outro_silence": OUTRO,
        "duration_seconds": duration, "sample_rate": sr,
        "audio_processing": "Three source excerpts in order; 5 ms edge ramps in quiet gaps; final post-sentence inhale removed with a 40 ms fade in the preceding silence; unchanged speech speed, levels, and video timeline.",
        "ending_repair": {
            "reason": "Brett heard an intake of breath after the final sentence, implying continuation.",
            "source_fade_start": ENDING_FADE_SOURCE[0],
            "source_silent_from": ENDING_FADE_SOURCE[1],
            "video_fade_start": round(source_map[-1]["video_in"] + ENDING_FADE_SOURCE[0] - source_map[-1]["source_in"], 6),
            "video_silent_from": round(source_map[-1]["video_in"] + ENDING_FADE_SOURCE[1] - source_map[-1]["source_in"], 6),
            "wording": "Complete final sentence retained; only the following quiet gap and inhale changed.",
        },
        "word_count": len(selected_words), "caption_count": len(cues),
        "caption_alignment": "Local Whisper timing aligned to the accepted transcript; no ASR wording substituted.",
        "on_screen_presenter_seconds": 0,
        "paid_presenter_trial": "Stopped by Brett because its value did not justify the credits.",
        "files": {f"{STEM}.{ext}": sha(FINAL / f"{STEM}.{ext}")
                  for ext in ("wav", "txt", "srt", "vtt")},
        "updated_at": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
    }
    write_json(ROOT / "lesson-manifest.json", manifest)
    print(json.dumps({"duration": duration, "words": len(selected_words),
                      "captions": len(cues), "alignment_ratio": ratio,
                      "alignment_differences": selected_differences}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
