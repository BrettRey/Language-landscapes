"""Voice-clone TTS pipeline for the Language Landscapes audiobook pilot.

Synthesizes narration from a text file on Modal GPUs, cloning the author's
voice from a short reference clip. Nothing runs until you invoke `modal run`.

Primary backend: Chatterbox TTS (Resemble AI), MIT licence.
Fallback backend: F5-TTS (CC-BY-NC-4.0 weights, evaluation only; see README).

Usage (from the project root):

    # Smoke test with the model's default voice, no reference clip needed:
    modal run scripts/voice/modal_tts.py \
        --text-file supplements/audio/preface-narration.txt \
        --out supplements/audio/preface-smoke.wav --no-ref

    # The real thing, once Brett's reference clip exists:
    modal run scripts/voice/modal_tts.py \
        --text-file supplements/audio/preface-narration.txt \
        --voice-ref path/to/brett-ref-10s.wav \
        --out supplements/audio/preface.wav

    # Fallback model (requires a reference clip; licence is non-commercial):
    modal run scripts/voice/modal_tts.py --backend f5 \
        --text-file supplements/audio/preface-narration.txt \
        --voice-ref path/to/brett-ref-10s.wav \
        --out supplements/audio/preface-f5.wav

Verification notes (all checked 2026-07-17, per the package-verification law):
- pip `modal` 1.5.2 exists (`pip index versions modal`).
- pip `chatterbox-tts` 0.1.7 exists (`pip index versions chatterbox-tts`);
  PyPI publisher is resemble-ai <engineering@resemble.ai>; requires Python
  >=3.10 and the repo says "developed and tested ... on Python 3.11".
- pip `f5-tts` 1.1.21 exists (`pip index versions f5-tts`).
- HF model `ResembleAI/chatterbox` returns HTTP 200 from
  https://huggingface.co/api/models/ResembleAI/chatterbox; licence: mit.
- HF model `SWivid/F5-TTS` returns HTTP 200; licence: cc-by-nc-4.0.
- Modal API (App, Image.debian_slim().pip_install, @app.function(gpu=...,
  timeout=...), @app.local_entrypoint, .remote, Volume.from_name(...,
  create_if_missing=True), volumes={...}) checked against modal.com/docs
  (guide/gpu, guide/timeouts, guide/apps, guide/volumes, examples/hello_world).
  Valid GPU strings include "T4", "L4", "A10"; the docs no longer list "A10G".
- Chatterbox Python API (ChatterboxTTS.from_pretrained(device=...),
  model.generate(text, audio_prompt_path=..., exaggeration=..., cfg_weight=...),
  model.sr) quoted from github.com/resemble-ai/chatterbox README.
- F5-TTS CLI (`f5-tts_infer-cli --model F5TTS_v1_Base --ref_audio ...
  --ref_text "" --gen_file ...`) quoted from the F5-TTS infer README, which
  also states that infer_cli "will automatically do chunk generation for
  longer text" and that leaving --ref_text "" has an ASR model transcribe
  the reference clip.
"""

import re
import sys

import modal

# ---------------------------------------------------------------------------
# Images and app
# ---------------------------------------------------------------------------

# HF_HOME points at the shared Volume so model weights download once and are
# reused across runs (background commits plus an explicit commit after load).
CHATTERBOX_IMAGE = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("ffmpeg")  # mp3 decode for reference clips, mp3 encode for --out
    .pip_install("chatterbox-tts==0.1.7")  # verified 2026-07-17, see module docstring
    .env({"HF_HOME": "/cache/huggingface"})
)

F5_IMAGE = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("ffmpeg")
    .pip_install("f5-tts==1.1.21")  # verified 2026-07-17, see module docstring
    .env({"HF_HOME": "/cache/huggingface"})
)

app = modal.App("language-landscapes-tts")

hf_cache = modal.Volume.from_name(
    "language-landscapes-hf-cache", create_if_missing=True
)

GPU_TYPE = "A10"  # $0.000306/s at Modal's published rates (2026-07-17).
# "T4" ($0.000164/s) also works if you want to halve the rate; Chatterbox is
# a 0.5B-parameter model and fits easily on either.

MAX_CHUNK_CHARS = 400  # conservative per-generate length for Chatterbox
DEFAULT_GAP_S = 0.6  # silence inserted between paragraphs


# ---------------------------------------------------------------------------
# Text handling (pure stdlib; runs locally)
# ---------------------------------------------------------------------------

def load_narration_text(path: str) -> str:
    """Read the narration file, dropping leading '#' comment lines."""
    with open(path, "r", encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    start = 0
    while start < len(lines) and (
        not lines[start].strip() or lines[start].lstrip().startswith("#")
    ):
        start += 1
    return "\n".join(lines[start:]).strip()


def split_sentences(paragraph: str, max_chars: int) -> list[str]:
    """Naive sentence split, good enough for packing into chunks. A single
    sentence longer than max_chars is sub-split at clause boundaries
    (semicolon or colon); if none exist it stays whole."""
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", paragraph.strip()) if s]
    out: list[str] = []
    for s in sentences:
        if len(s) <= max_chars:
            out.append(s)
        else:
            out.extend(p for p in re.split(r"(?<=[;:])\s+", s) if p)
    return out


def chunk_text(text: str, max_chars: int = MAX_CHUNK_CHARS) -> list[list[str]]:
    """Split text into paragraphs (blank-line boundaries), then pack each
    paragraph's sentences into chunks of at most max_chars.

    Returns a list of paragraphs, each a list of chunk strings. Paragraph
    boundaries are preserved so the synthesizer can insert silence there.
    """
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    out: list[list[str]] = []
    for para in paragraphs:
        para = " ".join(para.split())  # collapse internal newlines/whitespace
        if len(para) <= max_chars:
            out.append([para])
            continue
        chunks: list[str] = []
        current = ""
        for sentence in split_sentences(para, max_chars):
            if current and len(current) + 1 + len(sentence) > max_chars:
                chunks.append(current)
                current = sentence
            else:
                current = f"{current} {sentence}".strip()
        if current:
            chunks.append(current)
        out.append(chunks)
    return out


# ---------------------------------------------------------------------------
# Remote synthesis: Chatterbox (primary)
# ---------------------------------------------------------------------------

@app.function(
    image=CHATTERBOX_IMAGE,
    gpu=GPU_TYPE,
    timeout=3600,
    volumes={"/cache": hf_cache},
)
def synthesize_chatterbox(
    paragraphs: list[list[str]],
    voice_ref: bytes | None,
    ref_suffix: str,
    gap_s: float,
    out_format: str,
    exaggeration: float,
    cfg_weight: float,
) -> bytes:
    """Generate narration with Chatterbox, chunk by chunk, and return the
    concatenated audio as wav or mp3 bytes."""
    import subprocess
    import tempfile
    import time
    from pathlib import Path

    import torch
    import torchaudio
    from chatterbox.tts import ChatterboxTTS

    t0 = time.time()
    model = ChatterboxTTS.from_pretrained(device="cuda")
    hf_cache.commit()  # persist freshly downloaded weights for the next run
    print(f"model loaded in {time.time() - t0:.0f}s")

    workdir = Path(tempfile.mkdtemp())
    prompt_path = None
    if voice_ref is not None:
        prompt_path = str(workdir / f"voice-ref{ref_suffix}")
        Path(prompt_path).write_bytes(voice_ref)

    n_chunks = sum(len(p) for p in paragraphs)
    done = 0
    silence = torch.zeros(1, int(gap_s * model.sr))
    pieces: list[torch.Tensor] = []
    total_gen_s = 0.0

    for p_idx, para_chunks in enumerate(paragraphs):
        if p_idx > 0:
            pieces.append(silence)
        for chunk in para_chunks:
            kwargs: dict = {
                "exaggeration": exaggeration,
                "cfg_weight": cfg_weight,
            }
            if prompt_path is not None:
                kwargs["audio_prompt_path"] = prompt_path
            t1 = time.time()
            wav = model.generate(chunk, **kwargs)
            dt = time.time() - t1
            total_gen_s += dt
            done += 1
            audio_s = wav.shape[-1] / model.sr
            print(
                f"[{done}/{n_chunks}] {audio_s:5.1f}s audio in {dt:5.1f}s "
                f"(rtf {dt / max(audio_s, 0.1):.2f}): {chunk[:60]!r}"
            )
            pieces.append(wav.to("cpu"))

    audio = torch.cat(pieces, dim=1)
    total_audio_s = audio.shape[-1] / model.sr
    print(
        f"total: {total_audio_s / 60:.1f} min audio, "
        f"{total_gen_s / 60:.1f} min generation, "
        f"overall rtf {total_gen_s / total_audio_s:.2f}"
    )

    wav_path = workdir / "out.wav"
    torchaudio.save(str(wav_path), audio, model.sr)
    if out_format == "mp3":
        mp3_path = workdir / "out.mp3"
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-i", str(wav_path),
                "-codec:a", "libmp3lame", "-qscale:a", "2",
                str(mp3_path),
            ],
            check=True,
        )
        return mp3_path.read_bytes()
    return wav_path.read_bytes()


# ---------------------------------------------------------------------------
# Remote synthesis: F5-TTS (fallback; evaluation only, non-commercial weights)
# ---------------------------------------------------------------------------

@app.function(
    image=F5_IMAGE,
    gpu=GPU_TYPE,
    timeout=3600,
    volumes={"/cache": hf_cache},
)
def synthesize_f5(
    text: str,
    voice_ref: bytes,
    ref_suffix: str,
    out_format: str,
) -> bytes:
    """Generate narration with the F5-TTS CLI. The CLI chunks long text
    itself, so the whole text goes in one file. A reference clip is
    required; with --ref_text "" the CLI transcribes it via ASR (both
    behaviors documented in the F5-TTS infer README)."""
    import subprocess
    import tempfile
    from pathlib import Path

    workdir = Path(tempfile.mkdtemp())
    ref_path = workdir / f"voice-ref{ref_suffix}"
    ref_path.write_bytes(voice_ref)
    gen_path = workdir / "narration.txt"
    gen_path.write_text(text, encoding="utf-8")

    subprocess.run(
        [
            "f5-tts_infer-cli",
            "--model", "F5TTS_v1_Base",
            "--ref_audio", str(ref_path),
            "--ref_text", "",
            "--gen_file", str(gen_path),
        ],
        check=True,
        cwd=workdir,
    )
    hf_cache.commit()

    # The infer README documents an output_dir setting but not a stable CLI
    # output flag, so find the wav the CLI produced under the working dir.
    candidates = [p for p in workdir.rglob("*.wav") if p != ref_path]
    if not candidates:
        raise RuntimeError("f5-tts_infer-cli produced no wav file")
    wav_path = max(candidates, key=lambda p: p.stat().st_mtime)
    print(f"f5 output: {wav_path}")

    if out_format == "mp3":
        mp3_path = workdir / "out.mp3"
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-i", str(wav_path),
                "-codec:a", "libmp3lame", "-qscale:a", "2",
                str(mp3_path),
            ],
            check=True,
        )
        return mp3_path.read_bytes()
    return wav_path.read_bytes()


# ---------------------------------------------------------------------------
# Local entrypoint
# ---------------------------------------------------------------------------

@app.local_entrypoint()
def main(
    text_file: str,
    out: str,
    voice_ref: str = "",
    no_ref: bool = False,
    backend: str = "chatterbox",
    gap: float = DEFAULT_GAP_S,
    exaggeration: float = 0.5,
    cfg_weight: float = 0.5,
):
    """Narrate text_file to out (.wav or .mp3), cloning the voice in
    voice_ref, or using the model's default voice with --no-ref.

    exaggeration/cfg-weight apply to Chatterbox only. Its README: defaults
    (0.5, 0.5) "work well for most prompts"; for a fast-speaking reference,
    "lowering cfg_weight to around 0.3 can improve pacing".
    """
    from pathlib import Path

    out_suffix = Path(out).suffix.lower()
    if out_suffix not in (".wav", ".mp3"):
        sys.exit(f"--out must end in .wav or .mp3, got {out!r}")
    out_format = out_suffix.lstrip(".")

    if backend not in ("chatterbox", "f5"):
        sys.exit(f"--backend must be 'chatterbox' or 'f5', got {backend!r}")

    text = load_narration_text(text_file)
    if not text:
        sys.exit(f"{text_file} is empty after stripping comment lines")

    ref_bytes: bytes | None = None
    ref_suffix = ".wav"
    if no_ref:
        if backend == "f5":
            sys.exit("--no-ref is not available with --backend f5: "
                     "F5-TTS always needs a reference clip. Use the "
                     "chatterbox backend for the no-reference smoke test.")
        if voice_ref:
            sys.exit("pass either --voice-ref or --no-ref, not both")
    else:
        if not voice_ref:
            sys.exit("no reference clip given. Pass --voice-ref "
                     "path/to/clip.wav (or .mp3), or pass --no-ref to "
                     "smoke-test with the model's default voice.")
        ref_path = Path(voice_ref)
        if not ref_path.is_file():
            sys.exit(f"reference clip not found: {voice_ref}")
        ref_suffix = ref_path.suffix.lower() or ".wav"
        if ref_suffix not in (".wav", ".mp3"):
            sys.exit(f"--voice-ref must be .wav or .mp3, got {voice_ref!r}")
        ref_bytes = ref_path.read_bytes()

    if backend == "chatterbox":
        paragraphs = chunk_text(text)
        n_chunks = sum(len(p) for p in paragraphs)
        print(
            f"{len(paragraphs)} paragraphs, {n_chunks} chunks, "
            f"{len(text)} characters; gpu={GPU_TYPE}"
        )
        data = synthesize_chatterbox.remote(
            paragraphs, ref_bytes, ref_suffix, gap, out_format,
            exaggeration, cfg_weight,
        )
    else:
        print(f"{len(text)} characters via f5-tts_infer-cli; gpu={GPU_TYPE}")
        assert ref_bytes is not None
        data = synthesize_f5.remote(text, ref_bytes, ref_suffix, out_format)

    out_path = Path(out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)
    print(f"wrote {out_path} ({len(data) / 1_048_576:.1f} MiB)")
