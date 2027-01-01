"""Kokoro-82M narration on Modal: stock voices, no cloning.

Benchmark for the disclosed-synthetic-narrator option (not Brett's voice).
Verified 2026-07-17: pip `kokoro` 0.7.16 (`pip index versions kokoro`);
HF model `hexgrad/Kokoro-82M` (API HTTP 200). Apache-2.0 (model card).

Usage:
    modal run scripts/voice/modal_kokoro.py \
        --text-file supplements/audio/preface-test-short.txt \
        --voice am_michael \
        --out supplements/audio/ab/v5-kokoro-am_michael.wav

Voices: Kokoro ships stock voices named <lang><gender>_<name>, e.g.
am_michael / am_adam (American male), bm_george / bm_lewis (British male),
af_heart / af_bella, bf_emma. No Canadian English voice exists.
"""

import sys
from pathlib import Path

import modal

app = modal.App("language-landscapes-kokoro")

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("espeak-ng", "ffmpeg")  # espeak-ng: kokoro G2P fallback
    .pip_install("kokoro==0.7.16", "soundfile", "numpy", "torch")
)

vol = modal.Volume.from_name("kokoro-cache", create_if_missing=True)


def _paragraphs(text: str) -> list[str]:
    """Split narration text into paragraphs, dropping leading # comments."""
    lines = text.splitlines()
    start = 0
    while start < len(lines) and (
        not lines[start].strip() or lines[start].lstrip().startswith("#")
    ):
        start += 1
    body = "\n".join(lines[start:])
    return [p.strip() for p in body.split("\n\n") if p.strip()]


@app.function(image=image, gpu="T4", timeout=1200, volumes={"/cache": vol})
def synth(text: str, voice: str) -> bytes:
    import io
    import time

    import numpy as np
    import soundfile as sf
    from kokoro import KPipeline

    t0 = time.time()
    pipe = KPipeline(lang_code=voice[0])  # 'a' American, 'b' British
    chunks: list[np.ndarray] = []
    gap = np.zeros(int(0.6 * 24000), dtype=np.float32)
    for para in _paragraphs(text):
        for _, _, audio in pipe(para, voice=voice):
            chunks.append(np.asarray(audio, dtype=np.float32))
        chunks.append(gap)
    wav = np.concatenate(chunks)
    dur = len(wav) / 24000
    gen = time.time() - t0
    print(f"kokoro {voice}: {dur:.1f}s audio in {gen:.1f}s (rtf {gen / dur:.2f})")
    buf = io.BytesIO()
    sf.write(buf, wav, 24000, format="WAV")
    return buf.getvalue()


@app.local_entrypoint()
def main(text_file: str, out: str, voice: str = "am_michael"):
    text = Path(text_file).read_text()
    if not out.endswith(".wav"):
        sys.exit("--out must end in .wav")
    audio = synth.remote(text, voice)
    Path(out).write_bytes(audio)
    print(f"wrote {out} ({len(audio) / 1e6:.1f} MB)")
