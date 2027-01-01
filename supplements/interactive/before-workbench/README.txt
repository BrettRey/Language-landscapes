BEFORE WORKBENCH — LOCAL PROTOTYPE

Open the URL in qa/preview.json while its server is running. Only dist/ is served.

To start it again from this directory:
  python3 -m http.server 8765 --bind 127.0.0.1 --directory dist
Then open http://127.0.0.1:8765/ in a browser. A new port has separate browser-local storage, so keep the same origin when resuming a draft.

Authoring:
  dist/content.js — linguistic examples, choices, feedback, annotated account, source notes
  dist/app.js — interaction, draft storage and copy controls
  dist/styles.css — layout and responsive rules
  dist/tokens.css — copy of the shared Language Landscapes design tokens
  dist/rehearsal-prompt.txt — prompt used for the LLM handoff, including the explicit quickly/Adv baseline
  dist/webmcp.js — optional imperative tool registration for browsers that support document.modelContext

The teaching content follows the approved next-build-plan-2026-10-04.md and the revised interactive proposal. The feedback is authored, not a model-generated assessment of the reader's prose. Nothing is sent to an LLM by this page. The reader chooses whether to copy the prompt into their own LLM.

QA:
  qa/interaction-checks.json — 52 interaction checks, no runtime errors
  qa/source-check.json — source match for 11 examples and 3 marked judgments; original five chapter hashes unchanged
  qa/keyboard-and-tools.json — keyboard coverage and exact environment limitations
  qa/build-record.json — delivered files, hashes, scope and approval record
  qa/check-workbench.mjs and qa/check-keyboard-and-tools.mjs — replay scripts using the existing local Playwright installation; no application dependencies were added
  qa/*.png — visual checks using simulated input, not actual reader responses

Full keyboard-only completion is not claimed: the macOS headless browser ignored key selection in native menus, including a bare select with no application code. The other controls and the prediction-to-comparison journey passed keyboard checks. CUA native/browser controls were unavailable. WebMCP was contract-tested with a registration mock; no native integration verification is claimed.

Local only. There is no registered or deployed Sites project. .openai/hosting.json declares the static dist directory for a possible later hosting step.
