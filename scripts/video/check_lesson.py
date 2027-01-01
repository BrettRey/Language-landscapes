#!/usr/bin/env python3
"""Check the rendered lesson against its source audio, captions, and frames."""
import io
import json
import re
import subprocess
import wave

import numpy as np
from PIL import Image

from prepare_lesson import BUILD, FINAL, PROJECT, ROOT, STEM, sha, write_json


def pcm(path):
    with wave.open(str(path)) as w:
        assert w.getsampwidth() == 2 and w.getnchannels() == 1
        return w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")


def captions(path):
    blocks = path.read_text().strip().split("\n\n")
    return [" ".join(b.splitlines()[2:]) for b in blocks]


def main():
    evidence = ROOT / "evidence/final-checks"
    evidence.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((ROOT / "lesson-manifest.json").read_text())
    scenes = json.loads((ROOT / "lesson-scenes.json").read_text())
    video = FINAL / f"{STEM}.mp4"
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)]))
    write_json(evidence / "ffprobe.json", probe)
    streams = {s["codec_type"]: s for s in probe["streams"]}
    v, a, s = (streams[k] for k in ("video", "audio", "subtitle"))
    assert (v["codec_name"], v["width"], v["height"], v["pix_fmt"], v["r_frame_rate"]) == (
        "h264", 1280, 720, "yuv420p", "25/1")
    assert a["codec_name"] == "aac" and a["channels"] == 1
    assert s["codec_name"] == "mov_text" and s["tags"]["language"] == "eng"
    assert abs(float(probe["format"]["duration"]) - manifest["duration_seconds"]) <= .04
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(video), "-f", "null", "-"], check=True)
    roundtrip = evidence / "captions-roundtrip.srt"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-map", "0:s:0", str(roundtrip)], check=True)
    original_captions = captions(FINAL / f"{STEM}.srt")
    assert captions(roundtrip) == original_captions
    transcript = (FINAL / f"{STEM}.txt").read_text()
    assert " ".join(original_captions).split() == transcript.split()
    cues = json.loads((BUILD / "captions.json").read_text())
    assert len(cues) == manifest["caption_count"]
    assert all(0 <= c["start"] < c["end"] <= manifest["duration_seconds"] for c in cues)
    assert all(a["end"] <= b["start"] for a, b in zip(cues, cues[1:]))

    source = PROJECT / manifest["source_audio"]
    assert sha(source) == manifest["source_sha256"]
    sr, original = pcm(source)
    rate, assembled = pcm(FINAL / f"{STEM}.wav")
    assert rate == sr == manifest["sample_rate"]
    assert abs(len(assembled) / rate - manifest["duration_seconds"]) < 1 / rate
    peak = float(np.max(np.abs(assembled.astype(np.int32))))
    assert peak < 32767
    checks = []
    # Speech stays identical before the recorded final post-sentence repair.
    ramp = round(.005 * rate) + 1
    for clip in manifest["source_map"]:
        first, last = round(clip["source_in"] * sr), round(clip["source_out"] * sr)
        dest = round(clip["video_in"] * rate)
        compare_last = last - ramp
        if clip["id"] == "teaching-purpose" and "ending_repair" in manifest:
            compare_last = min(compare_last, round(manifest["ending_repair"]["source_fade_start"] * sr))
        expected = original[first + ramp:compare_last]
        actual = assembled[dest + ramp:dest + compare_last - first]
        assert np.array_equal(expected, actual), clip["id"]
        checks.append({"clip": clip["id"], "speech_samples_match_source": True})
    if "ending_repair" in manifest:
        silent_from = round(manifest["ending_repair"]["video_silent_from"] * rate)
        assert np.count_nonzero(assembled[silent_from:]) == 0

    assert scenes[0]["start"] == 0 and scenes[-1]["end"] == manifest["duration_seconds"]
    assert all(a["end"] == b["start"] for a, b in zip(scenes, scenes[1:]))
    comparisons = []
    # Every teaching state must actually appear in the encoded video at its cue.
    for scene in scenes:
        t = (scene["start"] + scene["end"]) / 2
        decoded = subprocess.check_output([
            "ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video),
            "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"])
        with Image.open(io.BytesIO(decoded)) as im:
            actual = np.array(im.convert("RGB"), dtype=np.float32)
        with Image.open(BUILD / "frames" / f"{scene['id']}.png") as im:
            expected = np.array(im.convert("RGB"), dtype=np.float32)
        error = float(np.abs(actual - expected).mean())
        assert error < 2, (scene["id"], t, error)
        comparisons.append({"scene": scene["id"], "time": round(t, 3),
                            "mean_absolute_pixel_error": round(error, 4)})
        if scene["id"] in ("19-even", "28-action-uses", "36-failures", "45-end"):
            (evidence / f"encoded-{scene['id']}.png").write_bytes(decoded)

    report = {
        "status": "passed", "full_decode": "No errors", "duration_seconds": float(probe["format"]["duration"]),
        "caption_cues": len(cues), "caption_text_matches_transcript": True,
        "caption_track_roundtrip": "Exact text match", "audio_peak_dbfs": round(20 * np.log10(peak / 32768), 2),
        "source_audio_checks": checks, "encoded_scene_checks": comparisons,
        "ending_repair": manifest.get("ending_repair"),
        "visual_review": "Contact sheet and all distinct diagram/text templates inspected; no clipping or overlaps found.",
        "local_recognition_check": "Only will/we'll and the spelling of salmorejo differed; no missing words at the edits.",
        "performance_basis": "Reuses Brett's accepted narration; no new human listening-test claim.",
    }
    write_json(evidence / "verification.json", report)
    print(f"Passed: {len(scenes)} encoded scenes, {len(cues)} captions, three source-identical speech excerpts, full decode.")


if __name__ == "__main__":
    main()
