# Language Landscapes supplements: design identity
<!-- SUMMARY: Shared design tokens for hub, slides, games, companion (book-derived, not template design) · status: v1, pending Brett's pilot approval · updated: 2026-07-17 -->

Brett's mandate (2026-07-17 review): not standard Claude design. The identity derives from the book and the existing site, and every supplement uses it.

## Sources

- Site (brettreynolds.ca): EB Garamond (Google Fonts) with Georgia fallback; maroon `#800020` links; small-caps headings; cream `#faf7f1` used on slide pages; en-dashes with spaces, never em-dashes.
- Book accent palette (`localcommands.tex`, the colour edition's palette): green `#1B9E77`, orange `#D95F02`, purple `#7570B3`, pink `#E7298A`.
- Book register: friendly field-naturalist voice; observe, test, notice where it breaks.

## Tokens (see tokens.css)

- Background cream `#faf7f1`; text ink `#1a1a1a`; muted `#6b6b6b`; rules/hairlines `#e0d9cc`.
- Maroon `#800020` for links and primary actions only.
- The four book accents are semantic, not decorative: green = categories/correct, orange = functions/contrast, purple = secondary highlight, pink = attention/error. Use at most two per view.
- Serif throughout (EB Garamond, Georgia fallback). No sans-serif body text. Monospace only for IPA/code where needed.
- Mentions are italic. A focused string inside a mention is underlined (1px, 2px offset), keeping the italic (Brett, 2026-07-17). Not upright-in-italics (the LaTeX toggle) and not bold italic (the book's print convention); underline is the web supplements' convention.
- Brackets and parentheses inside a mention are upright, never italic (Brett, 2026-07-17; the house brackets-upright rule). In HTML: `<span class=br>` with `i .br { font-style: normal; }`. Build pipelines apply this at render time; Markdown sources stay clean.
- Headings: small caps, letter-spaced, not bold-heavy. Sentence case, never title case (Brett, 2026-07-17). Capitalize only the first word, proper nouns, and the book's own capitalized terms (Head, Subject, Determiner, NICER); headings quoted from the book keep the book's casing.
- Cards and boxes: 1px hairline borders, paper-flat. No drop shadows, no gradients, no rounded-pill buttons, no emoji, no dark hero sections.
- Interactive states: underline + maroon, background shifts within cream family.
- Every page footer: "CC BY 4.0 · Reynolds, Brett. 2026. *Language Landscapes: The ESL teacher's guide to how English works*. Berlin: Language Science Press. DOI 10.5281/zenodo.20612113" with links.

## Anti-patterns (what "standard Claude design" means, avoid all)

Inter/system-font sans stacks, purple-blue gradients, glassmorphism, emoji-decorated headings, card grids with heavy shadows, dark-mode-first palettes, centered hero with oversized rounded buttons.
