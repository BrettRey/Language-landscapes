"""CosyVoice voice-clone TTS path for the Language Landscapes audiobook pilot.

Second open-weights backend, built to test whether CosyVoice preserves the
author's Canadian accent better than Chatterbox (which Americanizes it).
Mirrors the CLI shape and paragraph chunking of modal_tts.py. Nothing runs
until you invoke `modal run`.

CosyVoice has no first-party pip package (the PyPI `cosyvoice` is a
third-party repackage; see scripts/voice/README.md), so the image clones the
official FunAudioLLM/CosyVoice repo at a pinned commit and installs its own
requirements.txt (minus training/TensorRT extras; see below).

Unlike Chatterbox, CosyVoice zero-shot cloning needs the TRANSCRIPT of the
reference clip (`--ref-text`, a literal string or a path to a .txt file).
Cloning quality depends on the transcript matching the audio exactly.

Usage (from the project root):

    modal run scripts/voice/modal_cosyvoice.py \
        --text-file supplements/audio/preface-test-short.txt \
        --voice-ref supplements/audio/voice-ref/brett-ref-B-26s-trimmed.wav \
        --ref-text supplements/audio/voice-ref/brett-ref-B-26s-trimmed.txt \
        --out supplements/audio/ab/v4-cosyvoice-refB.wav

    # Older CosyVoice 2 model instead of the default Fun-CosyVoice 3:
    modal run scripts/voice/modal_cosyvoice.py --model cosyvoice2 ...

Verification notes (all checked 2026-07-17, per the package-verification law):
- GitHub repo FunAudioLLM/CosyVoice exists; licence Apache-2.0 (GitHub API);
  default branch `main`; pinned commit 074ca6d = head of main, dated
  2026-05-25 ("Add FunAudioLLM ecosystem section...").
- Newer-model sweep: the HF API model list for author FunAudioLLM shows
  `FunAudioLLM/Fun-CosyVoice3-0.5B-2512` (the CosyVoice 3 release, 2025/12
  per the repo roadmap) as the newest CosyVoice TTS model. The repo README
  at the pinned commit: "We strongly recommend using Fun-CosyVoice3-0.5B for
  better performance." Its eval table reports test-en WER 2.24 / speaker
  similarity 71.8 for CV3 vs 2.57 / 65.9 for CosyVoice2.
- HF model `FunAudioLLM/Fun-CosyVoice3-0.5B-2512`: HTTP 200 from
  https://huggingface.co/api/models/...; cardData.license apache-2.0; not
  gated. Apache-2.0 permits shipping a CC BY audiobook.
- HF model `FunAudioLLM/CosyVoice2-0.5B`: HTTP 200; license apache-2.0.
- Python API quoted from example.py and cosyvoice/cli/cosyvoice.py at the
  pinned commit: `from cosyvoice.cli.cosyvoice import AutoModel`;
  `AutoModel(model_dir=...)` dispatches on which cosyvoice*.yaml the model
  dir contains; `inference_zero_shot(tts_text, prompt_text, prompt_wav_path,
  stream=False)` yields dicts with 'tts_speech'; `model.sample_rate`.
  example.py's CosyVoice3 zero-shot calls prefix the prompt transcript with
  "You are a helpful assistant.<|endofprompt|>"; its CosyVoice2 calls pass
  the bare transcript. example.py also does
  `sys.path.append('third_party/Matcha-TTS')` (a git submodule), handled
  here via PYTHONPATH in the image.
- requirements trim: at the pinned commit `deepspeed` is imported only by
  cosyvoice/bin/train.py and cosyvoice/utils/train_utils.py (training), and
  `tensorrt` only lazily inside load_trt/convert_onnx_to_trt (an opt-in
  speedup this script doesn't use), so both are dropped from the install
  (multi-GB savings). Everything else installs as pinned upstream.
- Python 3.10 matches the repo README's conda env (`python=3.10`).
"""

import re
import sys

import modal

# ---------------------------------------------------------------------------
# Image, app, volume
# ---------------------------------------------------------------------------

# Head of main at pin time (2026-07-17); includes CosyVoice 3 support.
COSYVOICE_COMMIT = "074ca6dc9e80a2f424f1f74b48bdd7d3fea531cc"

MODEL_IDS = {
    "cosyvoice3": "FunAudioLLM/Fun-CosyVoice3-0.5B-2512",  # default, recommended upstream
    "cosyvoice2": "FunAudioLLM/CosyVoice2-0.5B",
}

COSYVOICE_IMAGE = (
    modal.Image.debian_slim(python_version="3.10")  # repo README uses python=3.10
    .apt_install(
        "git",        # clone the source repo
        "ffmpeg",     # mp3 decode for reference clips, mp3 encode for --out
        "sox", "libsox-dev",  # README: "If you encounter sox compatibility issues"
        "build-essential",    # sdist builds (e.g. pyworld)
        "libgomp1",   # OpenMP runtime for onnxruntime
    )
    .run_commands(
        # Official install path: clone + submodule (third_party/Matcha-TTS).
        "git clone https://github.com/FunAudioLLM/CosyVoice.git /opt/CosyVoice"
        f" && cd /opt/CosyVoice && git checkout {COSYVOICE_COMMIT}"
        " && git submodule update --init --recursive",
        # Upstream requirements minus training/TensorRT extras (see docstring).
        # The file's --extra-index-url lines (pytorch cu121, onnxruntime-cuda-12)
        # survive the filter and pip honours them.
        # PIP_CONSTRAINT pins setuptools<81 inside pip's build-isolation envs:
        # openai-whisper==20231117 is an sdist whose setup.py imports
        # pkg_resources, removed from newer setuptools (observed failing on
        # Modal 2026-07-17: "ModuleNotFoundError: No module named
        # 'pkg_resources'" during 'Getting requirements to build wheel').
        "printf 'setuptools<81\\n' > /tmp/build-constraints.txt"
        " && cd /opt/CosyVoice"
        " && grep -vE '^(deepspeed|tensorrt)' requirements.txt > requirements-inference.txt"
        " && PIP_CONSTRAINT=/tmp/build-constraints.txt pip install -r requirements-inference.txt",
    )
    .env(
        {
            # What example.py's sys.path.append does, image-wide.
            "PYTHONPATH": "/opt/CosyVoice:/opt/CosyVoice/third_party/Matcha-TTS",
            # Shared volume so HF downloads persist across runs.
            "HF_HOME": "/cache/huggingface",
        }
    )
)

app = modal.App("language-landscapes-cosyvoice")

# Same volume as modal_tts.py; CosyVoice weights live under /cache/cosyvoice/.
hf_cache = modal.Volume.from_name(
    "language-landscapes-hf-cache", create_if_missing=True
)

GPU_TYPE = "A10"  # $0.000306/s at Modal's published rates (2026-07-17).

MAX_CHUNK_CHARS = 400  # per-call packing; CosyVoice further splits internally
DEFAULT_GAP_S = 0.6  # silence inserted between paragraphs


# ---------------------------------------------------------------------------
# Text handling (pure stdlib; runs locally; same logic as modal_tts.py)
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
# Remote synthesis
# ---------------------------------------------------------------------------

@app.function(
    image=COSYVOICE_IMAGE,
    gpu=GPU_TYPE,
    timeout=3600,
    volumes={"/cache": hf_cache},
)
def synthesize_cosyvoice(
    paragraphs: list[list[str]],
    voice_ref: bytes,
    ref_suffix: str,
    ref_text: str,
    gap_s: float,
    out_format: str,
    model_id: str,
    speed: float,
) -> bytes:
    """Generate narration with CosyVoice zero-shot cloning, chunk by chunk,
    and return the concatenated audio as wav or mp3 bytes."""
    import os
    import subprocess
    import tempfile
    import time
    from pathlib import Path

    import torch
    import torchaudio
    from cosyvoice.cli.cosyvoice import AutoModel

    # -- model weights: download once into the shared volume ---------------
    model_dir = f"/cache/cosyvoice/{model_id.split('/')[-1]}"
    yaml_markers = ("cosyvoice.yaml", "cosyvoice2.yaml", "cosyvoice3.yaml")
    if not any(os.path.exists(f"{model_dir}/{y}") for y in yaml_markers):
        from huggingface_hub import snapshot_download

        t0 = time.time()
        snapshot_download(model_id, local_dir=model_dir)
        hf_cache.commit()  # persist for the next run
        print(f"downloaded {model_id} in {time.time() - t0:.0f}s")

    t0 = time.time()
    # AutoModel dispatches CosyVoice/CosyVoice2/CosyVoice3 on the yaml file
    # present in model_dir (cosyvoice/cli/cosyvoice.py at the pinned commit).
    model = AutoModel(model_dir=model_dir)
    print(f"model loaded in {time.time() - t0:.0f}s "
          f"({type(model).__name__}, sample_rate={model.sample_rate})")

    # CosyVoice 3's example.py prefixes the zero-shot prompt transcript with
    # a system prompt; CosyVoice 2's passes the bare transcript.
    if type(model).__name__ == "CosyVoice3":
        prompt_text = "You are a helpful assistant.<|endofprompt|>" + ref_text
    else:
        prompt_text = ref_text

    workdir = Path(tempfile.mkdtemp())
    prompt_path = str(workdir / f"voice-ref{ref_suffix}")
    Path(prompt_path).write_bytes(voice_ref)

    n_chunks = sum(len(p) for p in paragraphs)
    done = 0
    silence = torch.zeros(1, int(gap_s * model.sample_rate))
    pieces: list[torch.Tensor] = []
    total_gen_s = 0.0

    for p_idx, para_chunks in enumerate(paragraphs):
        if p_idx > 0:
            pieces.append(silence)
        for chunk in para_chunks:
            t1 = time.time()
            # One chunk can yield several segments: CosyVoice's own frontend
            # re-splits text to its comfortable size (~80 tokens). Concatenate
            # them without extra silence; gaps go between paragraphs only.
            chunk_pieces = [
                out["tts_speech"].to("cpu")
                for out in model.inference_zero_shot(
                    chunk, prompt_text, prompt_path, stream=False, speed=speed
                )
            ]
            dt = time.time() - t1
            total_gen_s += dt
            done += 1
            wav = torch.cat(chunk_pieces, dim=1)
            audio_s = wav.shape[-1] / model.sample_rate
            print(
                f"[{done}/{n_chunks}] {audio_s:5.1f}s audio in {dt:5.1f}s "
                f"(rtf {dt / max(audio_s, 0.1):.2f}): {chunk[:60]!r}"
            )
            pieces.append(wav)

    audio = torch.cat(pieces, dim=1)
    total_audio_s = audio.shape[-1] / model.sample_rate
    print(
        f"total: {total_audio_s / 60:.1f} min audio, "
        f"{total_gen_s / 60:.1f} min generation, "
        f"overall rtf {total_gen_s / total_audio_s:.2f}"
    )

    wav_path = workdir / "out.wav"
    torchaudio.save(str(wav_path), audio, model.sample_rate)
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
    voice_ref: str,
    ref_text: str,
    gap: float = DEFAULT_GAP_S,
    model: str = "cosyvoice3",
    speed: float = 1.0,
):
    """Narrate text_file to out (.wav or .mp3), cloning the voice in
    voice_ref. ref_text is the exact transcript of the reference clip,
    given either literally or as a path to a .txt file. There is no
    no-reference mode: CosyVoice zero-shot cloning always needs the
    clip + transcript pair.
    """
    from pathlib import Path

    out_suffix = Path(out).suffix.lower()
    if out_suffix not in (".wav", ".mp3"):
        sys.exit(f"--out must end in .wav or .mp3, got {out!r}")
    out_format = out_suffix.lstrip(".")

    if model not in MODEL_IDS:
        sys.exit(f"--model must be one of {sorted(MODEL_IDS)}, got {model!r}")
    model_id = MODEL_IDS[model]

    text = load_narration_text(text_file)
    if not text:
        sys.exit(f"{text_file} is empty after stripping comment lines")

    ref_path = Path(voice_ref)
    if not ref_path.is_file():
        sys.exit(f"reference clip not found: {voice_ref}")
    ref_suffix = ref_path.suffix.lower() or ".wav"
    if ref_suffix not in (".wav", ".mp3"):
        sys.exit(f"--voice-ref must be .wav or .mp3, got {voice_ref!r}")
    ref_bytes = ref_path.read_bytes()

    # --ref-text: path to a .txt file, or the literal transcript string.
    ref_text_path = Path(ref_text)
    if ref_text_path.is_file():
        ref_text = ref_text_path.read_text(encoding="utf-8").strip()
    elif ref_text.endswith(".txt"):
        sys.exit(f"--ref-text looks like a path but the file is missing: {ref_text!r}")
    ref_text = " ".join(ref_text.split())
    if not ref_text:
        sys.exit("--ref-text is empty; CosyVoice needs the reference transcript")

    paragraphs = chunk_text(text)
    n_chunks = sum(len(p) for p in paragraphs)
    print(
        f"{len(paragraphs)} paragraphs, {n_chunks} chunks, "
        f"{len(text)} characters; model={model_id}; gpu={GPU_TYPE}"
    )
    data = synthesize_cosyvoice.remote(
        paragraphs, ref_bytes, ref_suffix, ref_text, gap, out_format,
        model_id, speed,
    )

    out_path = Path(out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)
    print(f"wrote {out_path} ({len(data) / 1_048_576:.1f} MiB)")
