# Audio production scripts
<!-- SUMMARY: Current ElevenLabs pilot and retained July open-weights setup notes · status: audio pilot accepted; video storyboard next · updated: 2026-09-06 -->

## Current pilot: September 2026

For current pronunciation and delivery preferences, use the
[narration sheet](../../supplements/audio/pronunciation-sheet.md). In
particular, Brett's 3 October 2026 instruction is to use natural contractions
in new narration even where the written text has full forms, except where a
contraction is ungrammatical or unnatural. Keep pronunciation respellings
separate from reader-facing text.

Brett approved the [audio plan](../../notes/2026-09-06-audio-companion-plan.md)
and [video presence plan](../../notes/2026-09-06-video-presence-plan.md).
The audio route is his professional **Audio textbook Brett** voice with
**Eleven Multilingual v2**, under a **25,000-credit ceiling**. The current
[pilot script package](../../supplements/audio/pilot-2026-09/pilot-scripts.md)
was reviewed on 6 September 2026. NICER is quoted and introduced as a named
set of properties. Approved inputs are frozen; actual takes and credit use
are recorded in the pilot `manifest.json`.

From the repository root, prepare the local draft inputs with:

```bash
python3 scripts/voice/prepare_pilot.py
```

This extracts only marked speech blocks, checks the 5,000-character input
limit and stage budgets, updates the review copy's count table, and writes
exact `.txt` inputs plus a source/take manifest under
`supplements/audio/pilot-2026-09/`. It makes no speech-service call. Run it
only when the review document is available for editing. It refuses to
overwrite an approved or generated pilot manifest.

Reference recordings, the preface WAV, and Chatterbox/CosyVoice comparison
WAVs already exist in `supplements/audio/`. The July 17 decision record
reports that open-weights cloning failed Brett's accent and delivery
criteria. No new open-weights tests are part of the approved September
pilot. The first September calibration is saved in ElevenLabs Audiobooks
(1:54 displayed, 1,595 credits charged). Brett judged the overall voice quite good and requested four local repairs:
a pause between the two soups, salmorejo pronunciation, NICER prominence,
and the final rising tag. A separate short repair chapter preserves the
original take and keeps the same voice settings. Brett found that literal
`\n\n` cues around NICER work, then supplied a performance recording for
the soup question and rising tag. He accepted both Actor Mode repairs.

The downloaded WAV originals are preserved in the pilot's `raw/` directory.
The complete [first reading](../../supplements/audio/pilot-2026-09/final/reading-a.mp3)
and [auxiliary-verbs reading](../../supplements/audio/pilot-2026-09/final/reading-b.mp3)
are assembled with transcripts and WAV copies in `final/`. Reading A reuses
the calibration opening, with the accepted soup take and food-name repair.
Brett requested an additional half-second before “Here's a thinking trap”
and “Our goal is not only”; both are inserted locally. The accepted rising
tag is retained as a separate reusable clip. The two readings have matched
loudness using constant gain, with measured true peaks at or below −1.5 dBTP.
The [assembly script](../../supplements/audio/pilot-2026-09/production/assemble-pilot.py)
records its cuts and processing in `qa/assembly-report.json`.

Local speech recognition checks passage coverage and helps locate edits;
it does not certify intonation or the deliberately ungrammatical forms.
Brett confirmed that the listening test passed on 6 September 2026. Both
assembled readings are accepted; the next deliverable is the video storyboard
and its separate generation quote. Known agent generation spend is **11,358
credits**, within the approved ceiling; the manifest separately reserves
462 credits of account activity not attributed to an agent generation.

## Historical setup: July 17, 2026

The following records the initial open-weights setup and its prices and
assumptions at that time. The September plan above governs current work.

Open-weights text-to-speech for the Language Landscapes audiobook pilot
(see `ai-companion/audiobook-pilot.md`). The pipeline runs on Modal's free
Starter credits ($30/month at 2026-07-17 published rates); no paid TTS API
is involved. ElevenLabs remains the deferred paid alternative if
open-weights quality falls short.

## Model choice

Primary: **Chatterbox TTS** (Resemble AI).

- Hugging Face id `ResembleAI/chatterbox`, licence **MIT** (verified via
  the HF API, 2026-07-17). MIT permits commercial audiobook use.
- pip package `chatterbox-tts`, current version **0.1.7** (verified with
  `pip index versions chatterbox-tts`, 2026-07-17; PyPI publisher is
  resemble-ai <engineering@resemble.ai>).
- Zero-shot voice cloning from a clip of about ten seconds; the README's
  own example passes `audio_prompt_path="your_10s_ref_clip.wav"`.
- English quality: Resemble reports Chatterbox "has been benchmarked
  against leading closed-source systems like ElevenLabs, and is
  consistently preferred in side-by-side evaluations" (their claim, their
  benchmark; the pilot will test it on Brett's material).
- Note: "Every audio file generated by Chatterbox includes Resemble AI's
  Perth (Perceptual Threshold) Watermarker", an imperceptible neural
  watermark (from the project README). Harmless for our use, worth knowing.

Fallback: **F5-TTS** (`--backend f5`).

- Hugging Face id `SWivid/F5-TTS`, HTTP 200; licence **CC-BY-NC-4.0**
  (verified 2026-07-17). Non-commercial: fine for pilot evaluation,
  **not usable for a sold audiobook**.
- pip package `f5-tts`, current version **1.1.21** (verified 2026-07-17).
- Strong English cloning; always requires a reference clip (no `--no-ref`).

Candidates evaluated and rejected (all checked 2026-07-17):

| Model | Verified id / package | Why not |
|---|---|---|
| XTTS-v2 (Coqui lineage) | `coqui/XTTS-v2` (HTTP 200); pip `coqui-tts` 0.27.5 (Idiap-maintained fork) | Coqui Public Model License is non-commercial; model card last modified 2023-12-11, weights unmaintained |
| Fish Speech / OpenAudio | `fishaudio/openaudio-s1-mini` redirects to `fishaudio/s1-mini` (HTTP 200) | Licence CC-BY-NC-SA-4.0, non-commercial |
| CosyVoice 2 | `FunAudioLLM/CosyVoice2-0.5B` (HTTP 200), licence Apache-2.0 | No first-party pip package. The PyPI `cosyvoice` (0.0.8) is a third-party repackage by Lucas Jin, not FunAudioLLM; official install is git-clone plus requirements. Licence-clean, so revisit if Chatterbox disappoints and F5's licence blocks shipping |

## One-time setup

```bash
pip install modal        # 1.5.2 verified via `pip index versions modal`, 2026-07-17
modal setup              # authenticate in the browser, once
```

Model weights download on first run and persist in a Modal Volume
(`language-landscapes-hf-cache`), so later runs skip the download.

## What Brett should record (for Chatterbox)

Chatterbox clones zero-shot from a short prompt. Its README example uses a
ten-second clip (`your_10s_ref_clip.wav`); there is no documented gain from
feeding it more. Supply:

- **10 to 20 seconds** of continuous speech, one speaker, no music or
  room noise. WAV preferred (mp3 accepted).
- Read in the **narration register you want for the audiobook**, per the
  pilot plan: "Do not train the voice on casual podcast audio if the
  target product is textbook narration." A paragraph of the preface is a
  good script.
- Steady pace. The Chatterbox README notes: "If the reference speaker has
  a fast speaking style, lowering `cfg_weight` to around `0.3` can improve
  pacing" (the script exposes `--cfg-weight`); defaults
  (`exaggeration=0.5`, `cfg_weight=0.5`) "work well for most prompts".

The 45 to 90 minute recording set in `ai-companion/audiobook-pilot.md` is
not needed for zero-shot cloning. It stays valuable for a future fine-tune
or an ElevenLabs professional clone, so still worth recording eventually.

If trying the F5 fallback, its infer README asks for slightly different
prep: "Use reference audio <12s and leave proper silence space (e.g. 1s)
at the end", since "Long reference audio will be clip short to ~12s."
With `--ref_text ""` (what the script passes) an ASR model transcribes the
clip automatically. One F5 quirk relevant to this book: "Uppercased
letters (best with form like K.F.C.) will be uttered letter by letter",
so CGEL may need respelling as C.G.E.L. in the narration file.

## Running the preface pilot

From the project root
(`books/forthcoming/language-landscapes/`):

```bash
# 1. Smoke test, default voice, before any recording exists:
modal run scripts/voice/modal_tts.py \
    --text-file supplements/audio/preface-narration.txt \
    --out supplements/audio/preface-smoke.wav --no-ref

# 2. With Brett's reference clip:
modal run scripts/voice/modal_tts.py \
    --text-file supplements/audio/preface-narration.txt \
    --voice-ref path/to/brett-ref-10s.wav \
    --out supplements/audio/preface.wav
```

Output can be `.wav` or `.mp3` (mp3 is encoded in the container with
ffmpeg). The script chunks at paragraph boundaries, packs long paragraphs
into sentence groups of at most 400 characters, and inserts 0.6 s of
silence between paragraphs (`--gap` to adjust). Per-chunk progress and a
real-time factor print as it runs, so the first run measures the actual
generation speed.

Fallback switch, one line: add `--backend f5` (and a `--voice-ref`;
F5 has no default-voice mode). Evaluation only, given its licence.

## Estimated GPU time and cost

Modal published rates, fetched 2026-07-17: A10 $0.000306/s (about
$1.10/h), T4 $0.000164/s (about $0.59/h). The script defaults to A10
(`GPU_TYPE` in `modal_tts.py`; "A10G" is no longer a listed GPU string).

Generation speed is unmeasured until the smoke test; the estimates below
assume Chatterbox generates between 0.5x and 2x real time on an A10, and
use the pilot plan's durations (preface about 5.6 min; full book about
121k words, about 13.0 h at 155 wpm).

- **Preface**: 3 to 12 min GPU time, **$0.06 to $0.25**, plus a few
  minutes of model download on the very first run.
- **Full pilot set** (preface + pragmatics + conversation, about 83 min
  audio): roughly **$0.75 to $3**.
- **Full book** (766k characters, about 13 h audio): 6.5 to 26 h GPU,
  **about $7 to $29 on A10** (or roughly half that on T4 if quality
  holds). Within the Starter plan's $30/month free credits, though the
  high end would need splitting across two months.

Replace these bounds with measured numbers after the smoke test; the
script prints the real-time factor.

## Deferred alternative

ElevenLabs (paid) is deferred, not rejected: revisit if the pilot fails
its success criteria (voice recognizably Brett's, consistent terminology,
listenable without the page; see `ai-companion/audiobook-pilot.md`). The
45-90 min recording set would feed its professional voice clone.
