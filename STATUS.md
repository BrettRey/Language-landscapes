---
manuscript_dirs: [sounak-bangla-standalone-kit]
slug: language-landscapes
kind: book
title: Language Landscapes
stage: complete
external: published
blocked_on: []
venue: Language Science Press (Textbooks in Language Sciences)
doi: 10.5281/zenodo.20612113
updated: 2026-10-04
source: [STATUS.md]
notes: >-
  Front matter added 2026-09-04 from the STATUS body, which records publication on
  2026-07-12 (confirmed 2026-07-16) at langsci-press.org/catalog/book/555. The
  registry had skipped this file silently for lack of front matter.
claim:
  argues: >-
    An introductory linguistics textbook (Textbooks in Language Sciences, Language Science
    Press, July 2026); a survey text with no single thesis to index.
  provenance: drafted-from-map
  claim_updated: 2026-09-04
---
# Language Landscapes -- STATUS

The [corrected English author’s edition and buildable source](https://github.com/BrettRey/Language-landscapes/releases/tag/en-2027-01.1) appeared on 1 January 2027. The 2026 publisher’s edition remains the version of record.
<!-- SUMMARY: Published textbook; Chapters 1–5 audio and approved errata live; Chapter 6 syntax-tree builder published and linked from the book hub · status: current · updated: 2026-10-04 -->

**Status:** **Published July 12, 2026.** Live at [langsci-press.org/catalog/book/555](https://langsci-press.org/catalog/book/555); publication confirmed July 16. DOI: [10.5281/zenodo.20612113](https://doi.org/10.5281/zenodo.20612113). ISBN (PDF) 978-3-96110-585-4, ISBN (Softcover) 978-3-98554-202-4. Textbooks in Language Sciences vol. 19. CC BY 4.0.
**Audio working files:** Moved to Google Drive on 11 December 2026: My Drive › LLM-CLI-projects › books › language-landscapes › supplements › audio (9,200 files, 22 GB). The `supplements/audio/` paths below refer to that copy. Only the 64 Chapter 2 text files kept in Git are also here, and Drive has newer versions of seven of them.
**Source:** Overleaf + local copy (extracted March 12, 2026)
**Series:** TBLS (Textbooks in Language Sciences), LangSci Press
**Editor:** Stefan Muller (St.Mueller@hu-berlin.de)
**Reviewer verdict:** Positive. Publish after revisions.

### Contacts

- **Stefan Muller** -- series editor (HU Berlin)
- **Antonio Machicao Y Priemer** (mapriema@hu-berlin.de) -- series co-editor
- **Kelsey Neely** (kelsey.neely@bbaw.de) -- series co-editor
- **Felix Kopecky** (felix.kopecky@langsci-press-gug.org) -- junior publication manager (handles indexes, technical LaTeX)
- **Sebastian Nordhoff** (sebastian.nordhoff@langsci-press-gug.org) -- technical (colors, style)

### Overleaf

Project link: https://www.overleaf.com/5333979836npdxspvphgdd#275821

---

## Review Summary

### What the reviewer liked
- Clear and engaging style; complex topics made transparent for non-technical audience
- Accessible for pre- and in-service teachers
- Welcome breadth: covers fluency and conversation (unusual for the genre)

### Substantive points

**Stefan pre-empted (no action needed):**
- Reviewer questions pedagogical value of syntax trees (Ch 6) and Jespersen Cycle (Ch 11). Stefan says keep both.

**Address in revision:**

1. **Teacher Language Awareness framing (Ch 1).** Add a paragraph spelling out the TLA rationale. Cite Andrews (2007) *Teacher Language Awareness* (CUP) and Bartels (2009) "Knowledge About Language" in *Cambridge Guide to SLTE* (pp. 125--134). This gives the whole book a principled answer to "why should teachers know linguistics?"

2. **Target audience.** Specify ESL vs EFL vs both in the introduction. Reviewer notes these pose different challenges.

3. **Learning goals.** Review across chapters. Flagged:
   - Ch 1: where does pedagogical grammar fall (everyday vs technical)?
   - Ch 8: "apply frequency-based principles" -- mechanics of application thin
   - Ch 14: "apply information packaging principles" -- HOW to improve clarity pedagogically is missing

4. **Pedagogical bridge.** Recurring note: linguistic description doesn't always connect to teaching practice. Flagged in Chs 3, 4, 5, 8, 9. Not a rewrite -- add bridging paragraphs or sharpen existing ones.

5. **"Traditional sources."** Define more precisely. Reviewer notes CGEL could itself be viewed as traditional.

6. **Competitor acknowledgement.** Reviewer lists: Berry (2021), Celce-Murcia & Larsen-Freeman (1999), Cowan (2008), Park-Johnson & Shin (2020), Parrott (2000), Valenzuela (2020). Consider positioning relative to these in the intro.

### Formatting requirements (Stefan)

**Series rules (non-negotiable, settled in June 2024 exchange):**
- No italics in numbered examples (series-wide rule). Normal text; italics only to highlight a specific word/constituent.
- No underlining anywhere.
- emph for emphasis; bold only where emph is impossible (and in headings).
- Use `langid` (not `language`) in bib entries for non-English works.

**Stage 1 (first):** Bold and underlining cleanup
- emph for emphasis, bold only where emph is impossible, no underlining
- Simplify multi-color / double-underline examples (Ch 15 especially)
- Ch 5: colored sentences probably unnecessary

**Stage 2:**
- Examples into langsci-gb4e environments
- Use TBLS predefined boxes with icons (see TBLS-Packages on HU Box link)
- Tables in LangSci style (see LangSci guidelines)
- Section cross-references instead of hyperlinked words (e.g., "see Section 2.3" not hyperlinked "interrogatives")
- URLs shown explicitly, e.g., as footnotes (for print version)
- Verify figure rights (e.g. p. 37)
- Check whether color in figures is necessary; use LangSci color scheme (Sebastian may help)
- Footnotes: fix any inverted footnote markers

### Files

- `review/general-review.pdf` -- 4-page review
- `review/annotated-manuscript.pdf` -- marked-up book PDF (large)
- Stefan's HU Box link: https://box.hu-berlin.de/d/7fe14e6fb70e4697bf18/ (TBLS packages, style guides)

---

### 2026-03-13 Session Notes (afternoon)
- Footnote markers: found 10 actual inverted markers (via balanced-brace parser; initial agent analysis overcounted at 28). Fixed across Chs 01, 02, 07, 08, 09. Most were artifacts of `\href` → `\footnote{\url{}}` conversion.
- Wrapfigure: 3 instances in Ch 6 verified compatible. No action needed.
- Color palette resolved: Tol palette stays. Color-coded text is content, not formatting.
- Stefan email re figure permissions: Brett signs copyright declaration, keeps confirmations on file.
- Revision letter fully rewritten with Rapoport framing. All TODOs cleared.
- Remaining: annotated manuscript PDF (inline comments), xkcd permission.

### 2026-03-13 Session Notes (evening)
- Humour audit: multi-model audit complete (Claude Opus 4.6 + Codex gpt-5.4, ~200 suggestions total).
- Codex batches 5-6 (Chs 1-10) successfully dispatched; earlier batches 1-2 had failed on regex escaping.
- Claude retry agents generated fresh suggestions for Chs 6, 7, 18 (original suggestions rejected or insufficient).
- 14 humour insertions implemented across 8 chapter files (Chs 3, 4, 5, 6, 7, 8, 9, 18).
- Brett's "consider" list (~60 items from Claude + Codex) remains for future consideration; only 14 were confirmed and implemented.
- Remaining: xkcd #2942 permission.

### 2026-03-14 Session Notes (morning)
- "Two categories, one label" insight implemented: new tblsframed box in Ch 3 ("When one label names two things") + enhanced definiteness opening + cross-references in Chs 1 and 5.
- Cross-references revised after Brett flagged initial versions as too mechanistic. Principle: grow from the surrounding argument, don't announce abstract frameworks.
- Added item 7 to revision letter for Stefan.

### 2026-03-14 Session Notes (earlier)
- Annotated manuscript PDF fully reviewed: 71 annotations extracted via pymupdf.
- All 17 typo corrections already present in current .tex source (PDF was October 2025 draft).
- 48 substantive comments cross-referenced against DECISIONS.md: all duplicate the general review points already addressed.
- New items addressed in revision letter: CGEL footnotes defended (gateway function), "non-affirmative" vs "NPI" terminology defended, tone concerns in Chs 2/10/16 defended.
- Annotated manuscript item is now complete. Only remaining item: xkcd #2942 permission.

### 2026-03-14 Session Notes (morning, continued)
- Revision letter refined: pulled back superlatives ("single most productive" → "extremely productive"), replaced evaluative framing ("correctly identified" → "helpfully identified," "rightly notes" → "notes"), cut "Fair point." as teacher-grading, passive to active ("An internal rhetoric audit was conducted" → "I conducted"), added "I believe the content was fair, but the ordering was not."
- Added "where" as preposition (Ch 19, p.440 annotation) to CGEL footnotes paragraph in revision letter.
- Three-wave editorial review dispatched via Codex (66 agents total):
  - Wave 1: Wendy Lesser (prose quality, micro)
  - Wave 2: Edward Mendelson (intellectual architecture, meso)
  - Wave 3: John McPhee (structural economy, macro)
  - All 66 reviews written to `editorial-reviews/wave-{1,2,3}-{lesser,mendelson,mcphee}/`
  - Synthesis produced: `editorial-reviews/synthesis.md`
- Key finding: book systematically over-scaffolds (announces, does, re-announces, summarizes). Brett's decision: keep structural scaffolding (audience needs handrails), cut only nervous verbal tics ("as I've pointed out," "to reiterate," "recall that").
- Six broken sentences / copy-paste errors fixed:
  - Ch 6, line 217+225: "helped"/"you" → "had"/"my breakfast" (copy-paste from different tree)
  - Ch 11, line 297: dangling "and" deleted
  - Ch 4, line 528: "we drive our cars run" → "we drive, our cars run"
  - Ch 5, line 683: "has come to," → "has come to express time,"
  - Ch 16, line 346: "should instructor" → "should an instructor"
  - Ch 4, line 430: "is possible speak" → "is possible: speak"

### 2026-03-14 Session Notes (evening)
- Full editorial pass from synthesis: verbal tics (11 cut), chapter endings (20 rewritten), structural trimming
- Ch 1: countability section trimmed ~58%, mid-chapter glossary relocated, glossary definitions improved from HPC book
- Ch 5: complementation bridging paragraph added
- Ch 13: "Fluency across skills" deleted, Tokyo anecdote relocated
- Ch 20: detector framing imported from HPC book, contingency point sharpened, Judgment Severity Range compressed
- All 8 chapter glossaries consolidated into single back-of-book glossary (chapters/glossary.tex)
- Ch 14 closing resolved via multi-model dispatch (Codex won)
- Epigraph research: 6 files generated (international + Canadian poets, oblique poetry). 47 Best Canadian Poetry PDFs downloaded for next-session reading
- Remaining synthesis items: Ch 5 aspect/tense resequencing, Ch 7 pronunciation goals + suprasegmentals, Ch 9 digital-age resequencing, Ch 12 subjects overbuilt, Ch 15 Renaissance passage, Ch 17 repair consolidation, Ch 19 taxonomy order, Ch 20 intro pre-announces
- Draft mode turned off; snapshot saved

### 2026-03-17 Session Notes (morning)
- Proofread pipeline tuned (5 iterations on Ch 1) and deployed across all 20 chapters + preface, acknowledgments, glossary, appendix
- Grammar fixes applied per chapter: comma splices, missing articles, agreement, typos, punctuation
- Semantic macros: \textit → \mention (3493), \textsc → \term (344), `` '' → \enquote{} (Chs 1-2)
- Bibliography audit: 25+ corrections (wrong authors/years/pages/URLs, missing metadata, brace protection)
- Ch 19: 44 stranded braces fixed, 5 \\\hfill line breaks added, example labels → \textsc
- Ch 4 answer key: "arrive selects to" → "at" (factual error)
- Dash audit (Bringhurst standard): 337→106 en-dashes. ~228 converted to commas/parentheses/colons/semicolons. Kept ~110 (dialogue, surprise pivots, self-corrections, structural disambiguation).
- GitHub repo created: https://github.com/BrettRey/Language-landscapes
- Revision letter sent to Stefan (with repo URL added).
- Remaining: AI-phrase revision pass, model names in acknowledgments

### 2026-04-13 Session Notes (evening)
- Full Stefan formatting pass against his complete comment letter (~55 items). All addressed.
- Bold removal: run-in labels folded into prose with \term{} (Chs 7, 8, 15, 18, 20), pseudo-headings → \subsubsection{} (Ch 20), table headers de-bolded (all chapters), list labels de-bolded (Chs 8, 13, 15, 16, 20), learning objectives de-bolded (Ch 13).
- Trees in Ch 6: 15 \ea...\z examples → \begin{figure} environments, all cross-references updated, Ch 11 labels renamed.
- Wrapfigure → figure (Ch 6, 3 instances).
- \& → "and" in cross-references (Chs 1, 5, 10, 11, 12, 19). Citation formatting normalized.
- Ch 1: itemize → \ea, tabulars → \ea, "Learning Objectives" → sentence case.
- Ch 3: uncaptioned table given float + caption.
- Ch 20: Turkish examples glossed with \gll (sourced from Wikipedia + Wiktionary, cross-checked against Göksel & Kerslake 2005). "Meaning Without Grammar" → \subsection*{}.
- Bibliography: ~40 entries corrected. DOIs added for all De Gruyter/Mouton/Foris/Benjamins books (5 new, all resolved against publisher pages). Addresses added to all books/incollections. 24 subtitle capitals brace-protected. 17 proper nouns/acronyms brace-protected. urldate added to 16 entries. Author names standardized (Nation, Gibson, Searle, Boothby, Culicover, Carver, Gough, Tunmer). Duplicate Huddleston entry merged. Malformed Robb DOI fixed.
- Author index: auto-generated from citations via biblatex indexing=cite (was empty, now 223 entries). .latexmkrc added for build workflow.
- Back cover blurb rewritten (naturalist metaphor, no bullet list).
- Li Xiang spacing fixed.
- Build: 536 pages, clean.

### 2026-04-16 Session Notes (morning)
- Ran a multi-pass LangSci sanity cleanup and prose-polish pass across the manuscript, bibliography, figure references, and localcommands; the local XeLaTeX build remained successful throughout.
- Prepared clean Overleaf sync bundles under `snapshots/overleaf-sync-2026-04-16/` (`text-only` and `full`) and added `scripts/compare_overleaf_export.sh` so Overleaf source ZIPs can be compared against the intended sync set instead of the noisy local workspace.
- Compared `/Users/brettreynolds/Downloads/Language_Landscapes(1).zip` against the prepared text-sync bundle. Overleaf matched repo HEAD for 23/25 touched text files. The only Overleaf-side differences were four missing lexical items in `chapters/appendix.tex` and a commented `\orcid` line in `localcommands.tex`. Overleaf was also missing the three new PDF figure files now referenced by the manuscript (`Track_gauge.pdf`, `Places_of_articulation.pdf`, `Great_Vowel_Shift2c.pdf`).
- Pruned 27 unused graphics from `figures/` using the actual build graph in `main.fls` and confirmed the project still builds afterward.
- Sebastian follow-up identified: `tipa` is banned. The manuscript can migrate to `langsci-textipa`, but Chapter 7, Chapter 19, and the glossary still contain residual `tipa` macros that need Unicode/`\textprimstress` replacements before the package switch is clean.
- Current practical next step on Overleaf: replace the `chapters/` folder, `localbibliography.bib`, and `localcommands.tex`, and upload the three required PDF figures. Then resolve the `tipa` conversion if Sebastian insists on immediate removal.

### 2026-04-28 Session Notes (afternoon)
- **Japanese translation review boards run on Ch 1 and Ch 2.** Five-reviewer panel each (academic Japanese translator, Japanese EFL teacher educator, Japanese linguistics scholar, bilingual copy editor, hostile reviewer). All on Opus.
- **Project-scope question is unresolved and recurs across both chapters**: faithful carry-over translation (current state) vs. localised Japanese edition. Hostile reviewer pushes hardest for the latter; copy editor and translator see polish-needed work; EFL educator and linguistics scholar split. Brett to decide before further chapter translations.
- **Cross-chapter recurring issues** (same problems in both chapters):
  - `\enquote{}` systematically replaced with 「」 (Ch 1: 38→0; Ch 2: 47→3). Need book-wide policy decision.
  - "Answer key" → "解答のヒント" (softens to "hints"). Both chapters.
  - Block-quote policy from translation plan §3 (English verbatim + Japanese gloss) is followed inconsistently. Ch 1: Allen 2008 quote replaced. Ch 2: Judges, Cook, Pullum quotes replaced; only Middlemarch compliant.
  - Inconsistent `\term{}` argument language (English vs Japanese vs bilingual).
  - Learning-objective typos at the very top of both chapters (Ch 1 line 86 `含外` → `除外`; Ch 2 line 7 `直言` → `方言`).
- **Ch 1 specific issues**: typo line 303 (`〜かどうかな`); determinative/determiner category-function distinction collapsed into 限定詞; 呼応/一致 doublet inconsistent; Allen 2008 quote not preserved per plan; epigraph (Kazim Ali) feels imported.
- **Ch 2 specific issues**: Samantha Nock epigraph silently deleted (entire `\epigraph{}` block missing); Judges 12:4 citation fabricated (`12:4-6 (新改訳聖書をもとに調整)` claims a Japanese Bible source while admitting modification — source-grounding violation); section title "Standard English(es)" loses the `(es)` plural that signals the chapter's central thesis; mommy-sock gloss meaning shift; `\textit{Middlemarch}` styling lost; `\term{}` over-applied (EN 8 → JA 18); 威信 (prestige) absent where Japanese sociolinguistic convention expects it; 方言 vs 変種 used inconsistently without gloss.
- **Localisation gaps** flagged by R2/R5 across both chapters: no engagement with 学校英文法 / 5文型 / 国語審議会 / 関西弁 stigmatisation / 沖縄語 displacement; no answer to the Japanese EFL teacher's actual classroom question ("which English do I teach?"); soup analogy doesn't transfer (スープ is a narrow loan-category in Japanese, not a fuzzy basic-level one); action/violation wordplay missing the obvious する-verbalisation parallel.
- **What works (consensus)**: です・ます register held cleanly; Nishimura code-switching passage in Ch 2 (added Japanese paraphrase) genuinely strengthens the original; VHS/Betamax analogy lands perfectly for Japanese readers; LaTeX integrity excellent (all 91 `\is{}` index tags exact in Ch 2; same for Ch 1); CGEL-aligned terminology spine (主要部/従属部, 語彙範疇, 法助動詞, 等位接続) defensible.
- **Pending decisions for Brett**: (1) project scope (carry-over vs localised); (2) `\enquote{}` book-wide policy; (3) block-quote treatment policy; (4) determinative/determiner Japanese coinage; (5) epigraph policy across all 20 chapters (translate? facing English+gloss? commission Japanese poems? drop?); (6) 呼応 vs 一致 single term.

### 2026-04-28 Session Notes (afternoon)
- Exported the manuscript into AI-companion assets under `ai-companion/export/`: `book_chunks.jsonl`, `book_manifest.json`, `chapter_stats.json`, and `table_of_contents.json`. The current corpus is 648 retrieval chunks, about 121k clean words, with an estimated 13.02 audiobook hours at 155 wpm.
- Built a first local AI companion server in `scripts/run_ai_companion_chat.py`, then replaced the single chat view with a fuller browser companion: landing page, `Read`, `Ask`, `Contents`, `Glossary`, `Index`, and a source-inspector modal. Web assets now live in `ai-companion/web/`.
- The current local companion is grounded in the exported book data and the manuscript sources. It uses local retrieval over `book_chunks.jsonl`, parses the glossary from `chapters/glossary.tex`, parses the subject index from `index-outline.tex` plus `localseealso.tex`, and supports optional OpenAI synthesis when `OPENAI_API_KEY` is set.
- Core product direction locked: `Read | Ask` is the main split; AI is subordinate to the book; chapter/section/source navigation beats any topographic-map metaphor.
- Added a defensive port fallback: if `8765` is already occupied, `python3 scripts/run_ai_companion_chat.py serve` now falls through to the next open port and reports the bound URL instead of crashing. This is specifically to coexist with Brett's shared-memory MCP server on 8765.
- Prepared both Claude Design and Artifact handoff packages under `ai-companion/design-handoff/` and `ai-companion/artifact-handoff/`, but the practical path forward is now to iterate on the local companion first and only then translate it into an Artifact-ready bundle.
- Verified the current Anthropic constraint from official docs: this repo can prepare an Artifact-ready bundle, but the actual Artifact creation/publish step still has to happen inside Claude rather than via a separate external API workflow.

### 2026-05-27 PM Provenance Audit
- Current tracked manuscript/production edits exactly match `snapshots/overleaf-sync-2026-04-16/text-only/` for all 28 files in that sync set: 23 chapter/front/back files, `localbibliography.bib`, `localcommands.tex`, and the three required PDF figures.
- The previous Overleaf comparison report (`snapshots/overleaf-compare/20260416-095846-text-only/`) shows the April 16 live Overleaf export lagging behind that intended sync set: three required PDF figures missing from Overleaf, 25 changed text/support files, and many extra local-only project files in the export.
- The dirty state is therefore a production-sync state, not casual source drift: commit/sync decisions should happen in a dedicated book-production session after a fresh Overleaf export comparison.
- Added `.gitignore` for generated LaTeX/index scratch files and OS/editor noise. It intentionally does not ignore PDFs, because figure PDFs can be source assets for LangSci.

### 2026-06-01 Session Notes (morning)
- Triaged the remaining PaperHive/GitHub issue tranche with Brett's judgments: ignored the editor's mistaken conjunction analyses (#244, #227, #161, #159), used Oxford spelling for #232, accepted #147 only for asking about `'ll`, and kept #111's capitalization principle while leaving the three flagged instances unchanged.
- Completed the example-typography cleanup: converted remaining `\strong{}` emphasis to `\emph{}`, handled split `\mention{A} B \mention{C}` body-text cases as continuous mentions with internal `\emph{}`, and revised the `sheeps` numbered example so examples are roman with explanations at the end in parentheses.
- Preserved italic `\mention{}` in appendix lexical catalogues of prepositions and determinatives; those are catalogues of forms, not numbered linguistic examples.
- Built successfully with `xelatex && biber && xelatex && xelatex` and standing warnings only; `git diff --check` passed.
- Shipped `be80906 Refine example typography and dialect markers` to `origin/master`.
- Prepared Overleaf upload bundle: `/Users/brettreynolds/Documents/LLM-CLI-projects/papers/Language_Landscapes-overleaf-be80906.zip` (20 MB, 132 files, curated source inputs only).

### 2026-06-06 Session Notes (morning)
- Brett uploaded the post-proofread source set to Overleaf: `chapters/`, `localbibliography.bib`, `localseealso.tex`, `backmatter.tex`, and `localpackages.tex`.
- Confirmed from git history that those files cover the Overleaf-relevant changes from the May 28--June 1 proofreading and typography pass.
- No Overleaf upload is needed for `.gitignore`, `DECISIONS.md`, or `STATUS.md`; those are local repository/tracking files.
- Next practical state: await Sebastian/Overleaf feedback, or download a fresh Overleaf source export and run `scripts/compare_overleaf_export.sh` if a verification pass is needed.

## Next Actions

- [x] Import Overleaf source to local folder
- [ ] Read annotated manuscript PDF for inline comments
- [x] Download TBLS-Packages from HU Box link
- [x] Stage 1: bold/underline cleanup (March 12--13)
  - [x] \uline → \emph, \uuline → \textbf, gaps → \gap (793→0)
  - [x] Strip outer \textit{} from numbered examples
  - [x] Bold cleanup (6 emphasis→\emph, 390 structural kept)
  - [x] \href → footnote URLs (32→0)
  - [x] Package cleanup (contour/soul removed)
  - [x] Color palette: Keep Tol palette -- content, not house-style formatting
- [x] Stage 2: LangSci formatting
  - [x] 2a: tcolorbox → langsci-tbls (146 boxes converted, March 12--13)
  - [x] 2b: Tables → booktabs (~16 formal tables)
  - [x] 2d: Figure verification (rights resolved; 4 replaced with originals, 1 permission secured, xkcd obtained)
  - [x] 2e: Footnote markers (10 inverted markers fixed)
  - [x] 2f: Bibliography langid -- all works English, no additions needed
  - [x] Wrapfigure: 3 in Ch 6, compatible with langscibook.cls
- [x] Substantive revisions (all 7 reviewer items addressed)
- [x] Revision letter drafted (Rapoport-compliant)
- [x] Read annotated manuscript PDF for inline comments
  - 71 annotations total (48 substantive, 17 typos, 6 highlight-only)
  - Substantive comments largely duplicate the general review: pedagogy gap, syntax trees, learning goals, audience -- all already addressed via the 7 reviewer items
  - CGEL footnote complaints (4 instances): respond in revision letter; footnotes orient readers who consult CGEL
  - 17 typo corrections (strikeouts/carets): to be applied
- [x] xkcd #2942 permission (obtained)
- [x] Epigraphs: all 20 AI-generated chapter epigraphs replaced with real Canadian poetry (19 BCP 2020/2023 + Ondaatje). Fair use; no permissions needed.
- [x] Build first local AI companion over the manuscript export
- [ ] Browser-test the richer local companion and tighten interaction flow based on live use
- [ ] Decide whether to convert the current local companion into a single-file Artifact-ready bundle for Claude
- [~] Ch 5 colour reword done locally (Fig 5.7 caption → "the end of the event"; Fig 5.9 → "the line ... and the line immediately above it"); both shorter/length-neutral. TODO: apply on Overleaf and confirm pagination unchanged.
- [~] Ch 15: footnote pointer added locally at the first colour mention (line 113, on p. 327, which has bottom whitespace to absorb the note, so pagination holds): `\footnote{The lexical chains are colour-coded in the open-access PDF.}`. Dropped the mid-clause "(see the PDF)" at 258 as redundant and pagination-risky. TODO: apply on Overleaf, confirm p. 327 body didn't gain an overflowing line; optionally wire URL to `\BookDOI` once set.
- [x] Sebastian (2026-07-07): no house boilerplate yet ("still finding our general approach"); p. 364 fine on BoD; do the local edits on Overleaf keeping pagination. Local build currently broken under TeX Live 2026, so pagination is verified on Overleaf, not locally.

### 2026-06-21 Session Notes (PM)

- **Localization effort has a roster.** People pages created for all five new edition recruits: Niel Sord (Tagalog), Murat Sabuncu (Turkish), Sounak Das (Bengali/Hindi), Afandi Setiawan (Indonesian), Pairoj Kunanupatham (Thai). Koike (Japanese) page already existed. All in `Project-Management/people/`. Languages floated to Pullum but not yet pursued: Chinese ("Larry"), Korean.
- **`/cross-pollinate` run** → `notes/cross-pollinate-20260621.md`. Anchored on the localization frontier. Top hits: Fricker (localization as metalinguistic enfranchisement), Agha (enregisterment; metapragmatic scaffolding per term), truth pluralism (one-concept/many-realizers frame for the translator guide), Powell convergence, Wolters Zipfian (Ch 8 bridge).
- **Five terminology-framing notes drafted** in `correspondence/` (one per new recruit), tailored to each open thread, pending Brett's send. Shared message: preserve the distinction/test, not the word; bilingual glossary defining by test.
- **Open:** Murat's three questions are answered in his draft but he's waiting on a reply; his note half-promises the master term list, attach it. Koike still needs a separately tailored note. Localizer-guidance materials (translator guide / metapragmatic-scaffolding brief) don't exist yet and are where the Fricker/Agha angles would land.
- Decisions logged in `DECISIONS.md` (terminology policy; correspondence scope).

### 2026-07-07 Session Notes

- **Print-colour decision.** North American print edition goes greyscale via BoD; not moving to Amazon/KDP. Sebastian flagged that NA printers can't do colour (loses yellow frames + blue/red content). Audited every colour figure: almost none is load-bearing. Photos, hotdog comic, and Wason cards (Fig 1.1, labelled "Blue"/"Red") all read in grey. Ch 5 timelines survive once prose stops naming line colours (Figs 5.7, 5.9). Only the Ch 15 cohesion passage genuinely needs colour; kept in the PDF, print readers pointed to the free colour OA version. Resolves the open Stage-2 item "check whether color in figures is necessary."
- **Extrapolation grounding.** LangSci reports print *margin* only (€8,680 in 2025, €9,260 in 2024) at ~€10/copy → ~870 copies/yr across the whole ~277-book catalogue, ~3/title/yr; print is ~0.1% of readership (656k PDF downloads in 2025). Hence "thirteen or so" NA print readers, and the case against paying for KDP colour. Sources: LangSci Achievements 2024/2025 blog posts; Support-us page (per-copy margin).
- **Emailed Sebastian** (`correspondence/2026-07-07-sebastian-nordhoff.md`, sent): confirms greyscale/BoD, proposes the Ch 15 footnote + colophon pointer, asks for house boilerplate for "colour figures in the online edition." Catalogue URL confirmed as book/555 (STATUS header); DOI pending publication.
- **Pending edits** (Brett's side): Ch 5 two-sentence reword; Ch 15 footnote + colophon (wire to `\BookDOI`).

### 2026-07-09 Session Notes (afternoon)

- **Zero-budget adoption strategy adopted:** `private/notes/adoption-strategy-2026-07-09.md`, Roughdraft-reviewed by Brett. Core logic: OA removes adoption friction ("free supplement now, core text in January 2027"); three tiers (publication week / Sept--Oct review requests + ~20 coordinator notes + course-fit one-pager / compounding OER-index, podcast, AI-companion assets); five assumptions with cheap tests up front; under two working days of Brett's time total.
- Both decisions logged in DECISIONS.md.
- **Next actionable block:** Tier 1 prep so launch day is a button-press: Sebastian coordination paragraph, updated LinkedIn/X drafts, brettreynolds.ca book page, warm-network email, Pullum endorsement draft, translator "book is live" notes.

### 2026-07-17 Session Notes

- Supplementary-material plan adopted after Roughdraft review (`notes/supplementary-material-plan-2026-07-17.md`); build started the same day (hub page, glossary trainer, static companion, pilot decks Chs 1+3, Modal voice scaffold). Voice path: open-weights first, no ElevenLabs for now.
- Sebastian emailed (2026-07-17): stale cover proof on catalogue page (reads TBLS 16; published PDF correctly says 19) + request to link the supplementary hub from book/555. Download-stats ask dropped: per-title download charts are published monthly as PNGs in the langsci/artwork GitHub repo (pattern: raw.githubusercontent.com/langsci/artwork/master/charts/<bookID>.png; 555.png not yet generated as of 2026-07-17; Brett's book 501 shows ~2,670 downloads at ~150/month). Adoption-strategy measurement source resolved. Awaiting reply.
- **Shutdown addendum (written 2026-07-24; session ended on the 4:10pm session limit).** Hub LIVE at brettreynolds.ca/language-landscapes/: book page (cover rendered from the published PDF; the catalogue's own cover PNG is a stale TBLS-16 proof, flagged to Sebastian), glossary trainer (96 entries, definitions diff-verified verbatim), static retrieval-only companion (client-side scoring at exact parity with the Python retriever; 2.76 MB data). Pilot decks Chs 1+3 verified (154/154 and 184/184 example strings) and design-approved with three typography rulings now in supplements/design/design-tokens.md (sentence-case headings; focus-in-mention underlined; brackets in mentions upright).
- 18-chapter deck batch (workflow wf_b8baf40c-13a) died wholesale on the session limit: 0 verified decks; 8 partial UNVERIFIED md drafts on disk (chs 02, 04-10; ch08 also html). Resume re-runs from scratch and overwrites the partials.
- Voice pilot: full preface generated in Brett's cloned voice (Chatterbox on Modal, $0.07, rtf 0.59) but rejected, as were A/B v1-v3 and CosyVoice3 v4 (accent + pausing/stress). See DECISIONS 2026-07-17 voice verdict. Reference clips cut from the Rick Rubin video live in supplements/audio/voice-ref/. Brett's open question (unanswered at cutoff): best non-cloned natural reader; Kokoro-82M verified, modal_kokoro.py ready, no samples yet.
- Errata candidates in notes/errata-candidates.md (Ch 3 answer key truncation, glossary aspect misfiled, stale catalogue cover).
- Book repo state: all supplements work (supplements/, scripts/voice/, scripts/export_static_companion.py, notes/*.md) is intentionally UNCOMMITTED pending a dedicated book-production session, per the 2026-05-27 provenance discipline. The website repo is committed and pushed.
- Next: (1) answer the narrator question, run Kokoro samples ($0); (2) ElevenLabs instant-clone test on Brett's account if his voice stays wanted; (3) resume the deck batch; (4) PPTX exports; (5) flip the hub slides section and push; (6) watch for Sebastian's reply and charts/555.png.

### 2026-08-29 Session Notes (translation programme check-in)

The notes on the translators and their editions are in `private/STATUS-full-2026-12-30.md`.

### 2026-09-07 Audio and video companion pilot

- Brett accepted Reading A (10:19) and Reading B (2:58), including the performed soup repair and locally adjusted pauses. Files and the accepted narration record are in `supplements/audio/pilot-2026-09/`.
- Brett stopped further paid presenter generation after the Aurora trial, judging it interesting but not worth the credits. The earlier 60,000-credit ceiling is superseded for further presenter requests. The received trial is archived; its actual charge remains unverified.
- At Brett's request, completed **What makes soup soup?**, a 5:28 local video using three selections from accepted Reading A and 45 teaching states. MP4, MP3, WAV, transcript, SRT, WebVTT, delivery notes, and verified ZIP are in `supplements/video/pilot-2026-09/`. Additional generation credits: **0**.
- Final checks passed: complete video/audio decode, all 45 encoded teaching states, 73 caption cues matching the accepted transcript, and unchanged speech samples between the quiet boundary ramps. Local recognition found no missing words at the edits. The completed video is ready for Brett's review; the prior acceptance covers the narration.
- Rebuild and verification scripts are in `scripts/video/`; exact source cuts, hashes, and verification are recorded in `supplements/video/pilot-2026-09/lesson-manifest.json`. The reviewed hybrid storyboard is explicitly marked historical.

- Brett’s first video review identified a trailing intake of breath after the final sentence. Removed it locally, preserving the complete final word and the existing silent closing-card hold. Replaced MP4, MP3, WAV, and ZIP; verification passed. No generation credits used.

### 2026-09-07 Chapter 1 narration preparation

- Brett accepted the video after its final breath repair and authorized preparing the rest of Chapter 1 for review.
- Prepared 39 new narration inputs (6,259 spoken words) and verified reuse of accepted Readings A and B against the current chapter. Estimated complete duration: 58–65 minutes. All 573 source lines have an explicit disposition; exercises, supplied keys, highlighted linguistic examples, and quoted passages were checked against the source.
- Roughdraft package: `supplements/audio/chapter-01-2026-09/chapter-01-scripts.md`, with three proposed adaptation clarifications, source snapshot, input manifest, and preparation evidence. First takes: 38,087 credits. Proposed additional ceiling: 44,000. Script and budget approval remain pending; no synthesis requested and no credits spent on this stage.

- **Script review complete:** Brett accepted all three adaptation decisions in Roughdraft. The 39 spoken blocks remain byte-identical to the reviewed draft; all preparation checks passed again. Review-editor formatting changes were repaired and replies preserved. Scripts are ready; the proposed additional 44,000-credit production ceiling is awaiting explicit approval. No generation has begun.

- **Production budget approved:** Brett authorized the additional 44,000 credits. Generation is waiting on the Chrome connection: the app and extension are running/enabled and the native-host manifest passes, but browser discovery returns no connections even after opening a fresh window. No generation requested; no new credits spent. Reconnect the browser plugin, then verify current balance and price and proceed without asking for budget approval again.

- Fresh-tab reconnection with an explicit @Chrome mention also returned no connected browsers. Official troubleshooting identifies a new chat as a way to clear chat-specific connection state. Saved a complete continuation record in `supplements/audio/chapter-01-2026-09/production-handoff.json`; budget approval remains valid and generation spend is still zero.

### 2026-09-07 Chapter 1 audio assembled

- Chrome reconnected in the resumed session. Generated and downloaded all 39 approved inputs with the accepted voice/settings. Verified spend: 38,087 credits of the authorized 44,000; 5,913 remain. All charges match script character counts; no paid retakes. Final verified account balance: 44,184.
- Assembled 1:01:09 of audio in 41 sections, with questions and answers separately navigable. Complete MP3, M4B with 41 chapters, WAV master, individual MP3/WAV tracks, playlist, transcript, written references, and a listening ZIP are in `supplements/audio/chapter-01-2026-09/final/`.
- Complete decode, 41 chapter markers, source/input/take hashes, transcript coverage, local links, ZIP integrity, and Chrome playback/section seeking passed. Both accepted pilot WAVs and their speech samples inside the chapter remain identical. Constant gain preserves peak headroom; a few dynamic sections remain slightly quieter.
- New narration is ready for listening review, not yet accepted. Two unresolved checks are collected in `supplements/audio/chapter-01-2026-09/qa/listening-review.html`: the specialist terms in I01 and the repeated-word noun answer list in N12. Local ASR and acoustic checks do not certify pronunciation or exact repeated-token coverage. No confirmed defect was used to justify a retake.
- The updated `production-handoff.json` points to the finished delivery and evidence. No TeX edits, commit/push, or additional presenter/video generation in this resumed production session.

- Published the Chapter 1 companion at https://brettreynolds.ca/language-landscapes/audio/chapter-01/ on Brett’s explicit instruction, and linked it from the Course text section at https://brettrey.github.io/TESL5002/. Website `bd660dc`; course `b3eaa66`. All 44 media assets verified; both live pages and audio loading/range requests passed.

### 2026-10-03 Chapter 2 audio completed and published

- Brett authorized completing Chapter 2 after the credit renewal and API setup. Generated the replacement X01 take and the ten deferred closing sections using the same professional voice, model, and settings. Actual charge: 4,905 credits, reconciled against response receipts, generation history, and the account balance; 116,362 credits remain. No additional repair generations were needed.
- The complete companion is 53:25 across 51 sections, including exercises, the answer key, and discussion questions. All forty usable recordings from the partial release retain identical audio samples. Original narration inputs remain unchanged; TESL was rendered as “tessel” in two API requests, following the script’s proposed pronunciation and the stated assumption after an unanswered optional question.
- Live at https://brettreynolds.ca/language-landscapes/audio/chapter-02/, linked from the book hub. Website commit `ba66b9c`; release `language-landscapes-chapter-02-audio-2026-10` has 53 verified assets. The complete MP3, M4B with 51 chapter markers, section MP3s, playlist, and transcript replace the partial edition. The September partial release is preserved locally and on GitHub.
- Full audio decoding, local transcript and ending checks, master sample placement, chapter markers, transcript coverage, uploaded hashes, live page contents, and all 53 public audio range requests passed. Browser playback could not be tested because the browser connection was unavailable. Automated checks do not establish human listening acceptance.
- Deliverables: `supplements/audio/chapter-02-2026-09/final/`. Production receipts and publication evidence: `production/completion-2026-10/`; audio QA: `qa/completion-2026-10/`, relative to the Chapter 2 directory.

### 2026-10-03 Chapter 3 audio completed and published

- Brett reviewed the narration in Roughdraft, approved the source corrections and guided table explanations, and authorized production within 28,000 credits. NP, VP, DP and PP remain abbreviated in speech; adjective phrase and adverb phrase are expanded. CGEL and L1 are introduced in full at first use. The complete pronoun and determinative tables remain in the written reference. The chapter’s TeX source is unchanged.
- Recorded all 55 sections using Audio textbook Brett and Eleven Multilingual v2. Initial repairs corrected the paragraph on objects, quotation eight in the subject exercise, and the closing NP cue. Three later sentence replacements use the accepted Flash v2 phoneme dictionary for preposition(s). Original takes and prior releases are preserved. First takes cost 23,631 credits; all repairs cost 588; total 24,219 of 28,000. Receipts reconcile with the account counter; the last verified balance is 92,143. The local duration changes used no credits.
- Live at https://brettreynolds.ca/language-landscapes/audio/chapter-03/, linked from the book hub: 1:08:29 across 55 sections. Current website commit `54919e3`; release `language-landscapes-chapter-03-audio-2026-10-r3` contains 57 assets: the complete MP3, M4B with 55 chapter markers, and 55 section MP3s. The text uses conventional written notation, such as NP and CGEL; pronunciation respellings remain in the recorded generation requests.
- Source and transcript coverage, local recognition and ending checks, full audio decoding, all master sample placements, chapter markers, both reference tables, uploaded hashes and sizes, five live page files, and 59 public byte-range requests passed. Browser playback was unavailable. Automated checks do not establish human listening acceptance or certify name pronunciation.
- Final files: `supplements/audio/chapter-03-2026-10/final/`. Review, budget, repair and publication evidence is retained under that chapter’s `production/` and `qa/` directories. Chapter 4 production and publication are recorded below.
- Brett’s preferences for natural contractions, preposition(s) pronunciation, and final-P timing are recorded in `supplements/audio/pronunciation-sheet.md`.
- **Pronunciation revision complete:** Brett accepted the dictionary pronunciation, Flash v2 voice, and longer second P in PPs, then requested similar timing for the other XPs. Checked all 89 NP/VP/DP/PP instances; lengthened 35 short final-P vowels across 19 sections and retained 54. Samples outside the processed vowel interiors are identical; all abbreviation sequences pass the transcript checks. The release includes the three dictionary sentence replacements and preserves 34 unaffected section MP3s and WAVs byte for byte. AAC headroom passed after adjustment. Only the selected samples have human listening approval. Evidence: `supplements/audio/chapter-03-2026-10/qa/xp-duration-repair.json` and `production/r3-publication.json`.
- The glossary trainer quiz now shares the Flashcards chapter selection and restricts both questions and answer choices to that scope. Default: “This chapter only”; cumulative and all-chapter review remain explicit choices. Live website fix `c1df3b9`; all 20 chapter mappings checked.

### 2026-10-03 Chapter 4 audio completed; errata published

- Following the discussion of the next script/quote deliverable, Brett said “OK, build it. I'm going to the gym.” Prepared the full adaptation of *Adverbs and prepositions* in `supplements/audio/chapter-04-2026-10/chapter-04-scripts.md`. After review, it has 54 sections, 7,819 words, 50,103 generation-input characters, about 60 minutes. Natural contractions and the accepted pronunciation/timing preferences are carried forward; the reader-facing text retains standard notation.
- Brett explicitly finished Roughdraft review and approved all six points: Part C3’s adverb examples, missing adverbs in Part A5, the Italian transport comparison, the Chapter 6 reference, qualification of three diagnostic examples, and clarification of the intended use of *likely*. All decisions are applied to the script and generation inputs. The returned review was intact; its six human comments are preserved with responses, and the raw return is archived. Source TeX remains unchanged.
- Brett authorized the **14,000-credit** allowance with “spend”. A continuous I01 sample passed technical checks before the full run. All 54 sections use Audio textbook Brett: Flash v2 with the accepted dictionary for English, Multilingual v2 for L04. All 58 requests reconcile against provider history and the account counter: **11,355 credits**, including 76 for repairs (one 11-credit take was unused). Unspent allowance: **2,645**; verified account balance: **80,788**.
- Preparation checks passed after corrections: all 795 source lines mapped; 887 checks of marked forms and numbered examples, with 854 direct matches and 33 inspected/documented adaptations; all eight cited records retained; input lengths/hashes and review markup verified. Evidence: `qa/preparation-check.json`, `qa/source-example-check.json`, `review-responses.json`, and `manifest.json` under the Chapter 4 directory.
- Published eight Chapter 4 entries at https://brettreynolds.ca/language-landscapes/errata/ on Brett’s instruction. Printed pages 81–83, 91, and 94–96 were checked in the official Zenodo PDF, including rendered pages. Existing Chapter 6 entries are retained. Desktop/mobile layout, links, images, Pages build, and byte-identical live HTML verified. Website commit `166ebac`; only the errata HTML was published. Evidence: `production/errata-publication.json` and `qa/errata/` under the Chapter 4 directory.
- Chapter 4 audio is live at https://brettreynolds.ca/language-landscapes/audio/chapter-04/ with 54 sections, MP3, M4B, section downloads, transcript, and written reference. The previous 59:51 revision is retained in release `language-landscapes-chapter-04-audio-2026-10-r2`; the author-voice revision below is current at **59:52**.
- Content checks cover every first take, with a second recognizer for flagged passages. Repairs address a compressed PPs token, “the door in the wall”, Italian *in mattinata* and *a*, and the final PPs contrast in P04. Inspected all 109 original phrase abbreviations and applied local final-P timing adjustments. Samples outside edited intervals are preserved; the donor paragraph has a separate duration record. No synthesis credits were used for timing edits.
- Full decode, exact master-track sample placement, 54 chapter markers and seek positions, transcript completeness, audio peaks, local links, desktop/mobile layout, 56 uploaded SHA-256 digests, 56 live byte-range responses, and five live page hashes passed. Live Chrome playback started at a section cue and advanced. This is technical and acoustic verification; Brett has not yet listened to the complete Chapter 4 recording. Final files and evidence: `supplements/audio/chapter-04-2026-10/final/`, `qa/delivery-verification.json`, `qa/page-check-live.json`, and `production/publication.json`.
- **Reported pronunciation repaired:** Brett identified /pri/ in I02’s opening “prepositions”, despite the dictionary being attached. Replaced only that occurrence with the word from his accepted Chapter 3 sample. All timings and the transcript are unchanged; the other 53 section MP3/WAV files remain byte-identical. The revised recording passed encoding and live playback checks. No further credits spent. This does not establish that every other occurrence has the correct vowel; a dictionary request and a matching ASR spelling are insufficient pronunciation evidence. Record: `qa/reported-preposition-repair.json`.
- **Listener feedback added to all four chapter pages:** each asks listeners to email Brett about unnatural pronunciation or delivery with a timestamp and description. The email link prefills the chapter and prompts for the timestamp, section title, and description at `brett.reynolds@humber.ca`. Generators and local companion pages also retain the request. All four prompts passed desktop/mobile checks; the latest verification covers eight live page hashes and all 56 revision assets. No email was sent.

### 2026-10-03 Separate-voice language revision (superseded)

- Brett requested French, Japanese, and Italian pronunciation for the existing examples, then authorized using Chrome to add the native voices. Added Nicolas (French), Otani (Japanese), and Marco Trox (Italian) through the ElevenLabs voice library. All other narration retains Brett’s approved voice.
- Replaced 25 occurrences across four sections: Chapter 1 K05 and Chapter 3 P05 (French), Chapter 2 MO2 (Japanese), and Chapter 4 L04 (Italian). English words in the Japanese code-switching example remain in Brett’s voice. Manuscript wording is unchanged.
- All three generation requests reconcile: **108 credits** (French 35, Japanese 26, Italian 47); verified account balance **80,680**. Durations: 1:01:09, 53:26, 1:08:29, and 59:52.
- Published release `language-landscapes-audio-languages-2026-10` (13 assets) and website commit `3788a97` (12 files). Complete MP3/M4B downloads, four changed section downloads, timestamps, playlists, and the Chapter 1 offline package are updated. The 197 unaffected section MP3/WAV files remain unchanged.
- Verified all media, chapter markers, transcript coverage, uploaded hashes, public byte ranges, live page hashes, and live desktop/mobile playback. Normalized overrides and per-section release URLs are retained in the chapter manifests and builders; all four repaired-section build paths preserve the repaired PCM exactly. No native-listener acceptance is claimed. Evidence: `supplements/audio/language-repairs-2026-10/publication.json` and `qa/`.

### 2026-10-03 All language examples restored to Brett’s own voice

- Brett objected to the unagreed substitution of other speakers. The earlier separate-voice revision is superseded; its **108-credit** cost remains recorded. Keeping the speaker’s identity is a requirement: a language change does not authorize a voice change.
- Brett tested a full Italian transport paragraph in **Audio textbook Brett** (`YFSTx4cpyCxtRJUfMTo8`, Multilingual v2), accepted its sound, and requested extraction, volume matching, and splicing for **all** French, Japanese, and Italian examples. He specified only the sentence containing each example for further context.
- Reused the four transport phrases from that accepted sample and generated three sentence-context takes for the remaining phrases. Replaced all **25 occurrences** in the four original Brett section WAVs; preserved the surrounding English and all **197 unaffected section files**. English words in the Japanese code-switching example remain unchanged.
- Cost: **564 new credits**, plus the previously approved **187-credit** sample, for **751 author-voice revision credits**; fresh account balance **79,929**. No paid retries. The provider history and account counter reconcile.
- Current public release: `language-landscapes-audio-brett-languages-2026-10`; website commit `602f7b7`. Updated 13 media/package assets and 12 companion files. Durations: **1:01:09**, **53:25**, **1:08:29**, and **59:52**. Chapter markers, section downloads, transcripts, playlists, and the Chapter 1 offline package are updated.
- All donor identities, extracted forms, audio encodes, source preservation, markers, upload hashes, live ranges/pages, and desktop/mobile section playback verified. Canonical manifests/builders retain the author-voice overrides and accurate credits. Full native-listener review is not claimed. Evidence: `supplements/audio/voice-language-repairs-2026-10/publication.json` and `qa/`.

### 2026-10-03 — Chapter 4 noun-stress repair

- Corrected the reported verb stress in “their conventional expressions for transport” (section 39). Reused noun-stressed *transport* from the existing Chapter 3 recording in Brett’s own voice; no new generation credits.
- Published the revised full MP3, M4B, and section MP3 in `language-landscapes-chapter-04-audio-2026-10-r3`; website commit `fb0e035`. All samples outside the replaced word, all 53 other sections, chapter timing, markers, and transcript wording are unchanged.
- Full decode/peak, exact preservation, upload digests, public media/page, and desktop/mobile playback checks passed. Acoustic analysis supports the stress correction; no new human listening acceptance is claimed. Evidence: `supplements/audio/chapter-04-2026-10/production/transport-repair/publication.json`.

## Chapter 5 audio completed — 3 October 2026

Prepared 69 sections, 8,531 words, 54,142 English input characters plus 172 Mandarin/French context characters. All 1,076 source lines are mapped, and 725 marked-form/example inventory entries have direct matches or documented adaptations. Brett completed the Roughdraft review with “rd done” and approved all nine marked proposals. Source TeX remains unchanged. Preparation and approval evidence: `supplements/audio/chapter-05-2026-10/qa/preparation-check.json` and `review-responses.json`.

Brett then authorized the 15,000-credit production allowance with “proceed”. The completed recording is **1:04:26**, with **69 sections**, full MP3, chaptered M4B, section downloads, transcript, playlist, and seven written-reference tables. All narration, including the Mandarin and French examples, uses **Audio textbook Brett**. Cost: **12,046 credits** (11,985 first takes plus 61 for two targeted repair requests), leaving **2,954** of the allowance and **67,883** account credits. Provider history, receipts, and account counter reconcile.

Applied 26 bounded local splices: three foreign-language examples, two exercise sentences, 17 occurrences of *infinitival(s)*, three compressed P tokens, and one past-participle *read*. Separately lengthened 32 final-P vowels in NP/VP/PP abbreviations. Verified the preservation of all other samples at each editing stage. Content recognition, pronunciation inspection, full-file decoding, peaks, track/master equality, 69 chapter markers, uploaded digests, live media ranges, and desktop/mobile playback checks passed. These are technical checks, not human listening certification.

On Brett’s errata reminder, added **16 Chapter 5 corrections and qualifications**, covering all nine approved review points, to the public errata page. Checked locations and typography against 13 rendered pages of the official published PDF (printed pages 105, 107–109, 111–114, and 118–122). Existing Chapter 4 and Chapter 6 entries are retained.

Live: https://brettreynolds.ca/language-landscapes/audio/chapter-05/ and https://brettreynolds.ca/language-landscapes/errata/#p105-lexical-be. Release: `language-landscapes-chapter-05-audio-2026-10`; website commit **6bcec8e**. Published exactly 71 media assets and six website files. Publication and verification records: `supplements/audio/chapter-05-2026-10/production/publication.json` and its referenced evidence.

## Chapter 6 tree builder published — 4 October 2026

Live at https://brettreynolds.ca/language-landscapes/tree-builder/ and linked from the book hub. Four guided examples support dragging, click/tap and keyboard construction, a resizable workspace, explanatory feedback, saved drafts, undo/redo, worked-tree comparison, and SVG/text export. Brett reviewed the local builder and authorized publication, requesting plain N and V labels for the noun and verb subclasses. Existing drafts and their histories retain their structure when those labels migrate.

Website commit **ac487b8** contains only seven application files and the hub link. Model, browser interaction, keyboard/touch, migration and export checks passed; all eight live files match the checked source, and live desktop/mobile navigation passed. The before workbench remains local. Record: `supplements/interactive/tree-builder/publication.json`.
