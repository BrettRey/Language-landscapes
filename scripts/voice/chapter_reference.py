#!/usr/bin/env python3
"""Turn the "Written reference" section of a chapter script into a reader-facing markdown reference.

The section in chapter-NN-scripts.md is a working document: it carries review comment codes, "not verified" notes,
source-paragraph dumps and pronunciation proposals. This module drops the internal subsections, rewrites the
internal sentences with explicit (asserted) replacements, and lints what is left. Nothing is added that the
script does not already say; every rewrite only removes process commentary or file paths.
"""
import re
from pathlib import Path

AUDIO = Path(__file__).resolve().parents[2] / 'supplements/audio'

# Subsections that are working notes, not reference material (matched on the heading text).
DROP_HEADINGS = ('Notation observations', 'Source paragraphs retained', 'Pronunciation proposals')

# Replacements common to every chapter: (before, after). Applied only where `before` occurs.
COMMON = [
    ('Retained from the chapter; not narrated.', ''),
    (' It carries no teaching content and is not narrated.', ' It carries no teaching content.'),
]

# Per chapter: ('s', before, after) exact replacement (must occur), ('re', pattern, after) regex (must match),
# ('section', heading, new heading, new body) replaces a whole subsection, ('column', heading, index) drops a table column.
RULES = {
 '07': [
  ('s', '`figures/Places_of_articulation.pdf` is a mid-sagittal diagram', 'The figure is a mid-sagittal diagram'),
  ('s', 'Tongue position list (lines 216 to 222): ', 'Tongue position: '),
  ('re', r'Vowel chart \(lines 163 to 201\), node positions.*?Caption: ', 'Vowel chart. Caption: '),
  ('s', ' A commented line (202) says the chart omits /ɒ/ because it is not in the author\'s repertoire.', ''),
  ('s', 'Tongue cross-section (`figures/Cardinal_vowel_tongue_position-front.png`):', 'Tongue cross-section:'),
  ('s', '| Where | As printed |', '| Section | As printed |'),
  ('s', '(`figures/fluid_speech_2x.png`, credited to Randall Munroe, xkcd 2942 in the printed caption)', '(credited to Randall Munroe, xkcd 2942, in the printed caption)'),
  ('s', '; see the notation observations below.', '.'),
  ('section', 'Citations in the chapter', 'Sources', '''- Derwing and Munro (2009), “Putting accent in its place: Rethinking obstacles to communication”, *Language Teaching* 42(4): 476–490.
- Derwing and Munro (2015), *Pronunciation Fundamentals*, John Benjamins.
- Munro and Derwing (1995), “Foreign accent, comprehensibility, and intelligibility in the speech of second language learners”, *Language Learning* 45(1): 73–97.
- Lippi-Green (2012), *English with an Accent*, 2nd edition, Routledge.
- Tatham and Morton (2006), *Speech Production and Perception*, Palgrave Macmillan (cited at p. 108).
- Akiyoshi Kitaoka, credited for the technique behind the strawberry figure.'''),
 ],
 '08': [
  ('s', 'The source caption: “A tree', 'The caption reads: “A tree'),
  ('s', 'The footnote to the shape and type sentence reads:', 'The footnote on *shape* and *type* reads:'),
  ('s', ' It is kept here and not narrated (see c11); I have not verified it.', ''),
  ('s', 'The source note says these frequencies', 'The chapter’s note says these frequencies'),
  ('s', ' See c13 on the unchecked figures.', ''),
  ('s', 'as labelled in `figures/vocab-size-est.png`; caption sources', 'as labelled in the chapter’s figure; caption sources'),
  ('s', 'read by eye from `figures/cumulative-families.png`; the plot has no data labels. The first point sits at about 50% for roughly a hundred and fifty families (not narrated).', 'read by eye from the chapter’s plot, which has no data labels. The first point sits at about 50% for roughly 150 families.'),
  ('section', 'Notation and footnotes', 'Notation and footnotes', '''*-(i)fy* in the verb-forming suffix list is written with the *i* in brackets in the book; the narration says “ify”. The footnote to “at the moment” points to https://www.ldoceonline.com/dictionary/at-the-moment. The Biber et al. page references in the chapter are 400 (verb-changing prefixes) and 401 (derivational affixes); Nation (2022: 29) is cited for proper nouns.'''),
  ('s', 'Bibliographic details are from the central bibliography.', 'Bibliographic details as in the book’s bibliography.'),
  ('re', r'\n\nSources I consulted for the comments:.*\Z', ''),
 ],
 '10': [
  ('s', 'Reproduced as printed in the chapter. The repeated “does does” and “Mr” are in the source. The transcript has not been checked against Nunn (1999).', 'Reproduced as printed in the chapter, including the repeated “does does”.'),
  ('s', 'Table as printed (comment c5: Brett, stet).', 'Table as printed.'),
  ('s', 'The bracketings reproduce the printed labels: the figures call the complements *Clause*. The narration calls them VPs, as in Chapter 5 (Brett, 28 October 2026: “use VP”); the figures remain as printed, and the mismatch is a candidate erratum.', 'The bracketings reproduce the labels printed in the figures, which call the complements *Clause*. The narration calls them VPs, as the chapter’s text does (the chapter uses “VP” where CGEL uses “clause”, as in Chapter 5).'),
  ('s', 'Records copied from the book’s bibliography (see `source/chapter-cited-records.bib`); none checked against the publication.', 'Records as given in the book’s bibliography.'),
  ('s', ' Not in the literature folder.', ''),
 ],
 '11': [
  ('s', 'Old English examples (lines 44–47 and 65–68)', 'Old English examples'),
  ('s', 'gehīered.  no(t)', 'gehīered.  \n  no(t)'),
  ('s', 'yfel dōn   no(t)', 'yfel dōn  \n  no(t)'),
  ('s', 'Unsourced in the chapter and not verified here (see c1). The narration reads the gloss and the translation only.', 'As printed in the chapter. The narration reads the gloss and the translation only.'),
  ('s', ' Row texts are as extracted from the rendered figure in the built PDF; the TikZ source builds them from separate nodes.', ''),
  ('s', 'Non-affirmative items in other languages: full examples (lines 530–572)', 'Non-affirmative items in other languages: full examples'),
  ('s', ' See c10 for the doubts about the Japanese gloss.', ''),
  ('section', 'Wallet example and the languages not named in the audio (lines 621–627)', 'The wallet example', '''The Japanese in the book: 机の上に無い？ (tsukue no ue ni nai?), ‘Isn't it on my desk?’; はい (hai); 机の上にある？ (tsukue no ue ni aru?), ‘Is it on my desk?’. The book’s sentence naming other languages is not read aloud: “There are many languages that follow the English approach (e.g., French and German) and many that follow the Japanese (e.g., Irish and Hungarian).”'''),
  ('s', 'Positive polarity items: the complete list (line 600)', 'Positive polarity items: the complete list'),
  ('s', ' The spoken list omits "a whole shitload" (c11).', ' The spoken list omits “a whole shitload”.'),
  ('section', 'Cross-references resolved', 'Cross-references', '''The chapters and sections the narration points to:

- Chapter 1, “Some key concepts, terms, and ways of thinking about English grammar”.
- Chapter 2, “Standards, Standard Englishes, and what to teach”.
- Chapter 3, the box “When one label names two things”.
- Chapter 8, “Analysing vocabulary”: the Morphology section (affixation) and “The frequency blindness problem”.
- Chapter 10, “Questions and interrogatives”: the Do support section and “Subject–auxiliary inversion and fronting”.
- Chapter 16, “Pragmatics”.
- Chapter 18, “Subordination and coordination”: the Coordination section.'''),
  ('re', r'The trees were read from the rendered figure PDFs \(.*?\)\. Each is narrated', 'Each tree is narrated'),
  ('section', 'Sources and terminology', 'Sources and terminology', '''The chapter’s citations, with bibliographic data as in the book’s bibliography:

- Jespersen, *Negation in English and Other Languages*; the printed book cites the 2025 Language Science Press edition (ed. Brett Reynolds and Peter Evans, doi 10.5281/zenodo.14843487).
- Gilman, ed. (1989), *Webster's Dictionary of English Usage*, Merriam-Webster (cited at p. 365).
- Brainerd (1989), “The contractions of *not*: A historical note”, *Journal of English Linguistics* 22(2): 176–196, doi 10.1177/007542428902200202.
- Denison (1985), “The origins of periphrastic *do*: Ellegård and Visser reconsidered”, in Eaton et al. (eds.), *Papers from the 4th International Conference on English Historical Linguistics*, John Benjamins, pp. 45–60, doi 10.1075/cilt.41.07den.
- Israel (2011), *The Grammar of Polarity: Pragmatics, Sensitivity, and the Logic of Scales*, Cambridge University Press (quoted at p. 28; cited at pp. 3–4 and 258–265).
- Valentine (2001), *Nishnaabemwin Reference Grammar*, University of Toronto Press (cited at p. 843).
- “An LOL Story: OK Is Born in Boston in 1839”, New England Historical Society (2016).

The chapter departs from CGEL in calling the complement of a verb a VP where CGEL would say clause (see the chapter’s footnote), and the narration preserves that choice and says so. Verbal-negation *be* in negative imperatives is treated as the CGEL exception adopted in Chapter 5; the Chapter 11 tree agrees.'''),
 ],
 '16': [
  ('s', 'The book’s list, narrated in P08 as “a rough guide”:', 'The book’s list, narrated as “a rough guide”:'),
  ('section', 'Cross-references resolved for narration', 'Cross-references', '''The narration points to these sections of other chapters:

- the section “Questioning grammaticality” in Chapter 2 (2.3)
- the section “Dropping subjects” in Chapter 12 (12.1.2)
- the box “Use complete sentences” in Chapter 15 (in 15.3.2)
- the section “Abductive bridging and coherence” in Chapter 15 (15.4)
- the section on the frequency blindness problem in Chapter 8 (8.6.2)'''),
  ('s', 'Routine adaptations', 'How the narration adapts the text'),
  ('s', 'No inventory file accompanies this draft; these are the routine spoken adaptations. ', ''),
 ],
 '17': [
  ('s', 'O04 narrates the labels; section references are given here by title.', 'The narration reads the labels; section references are given here by title.'),
  ('s', '\n\nI checked this against the chapter’s printed lines only, not against the corpus text.', ''),
  ('s', ' the final word of the first speaker’s turn is printed as a term. One line, “but they still do.”, is printed upright where the rest are italic, which looks like a formatting slip.', ''),
  ('s', 'The emoji (`figures/emoji.png`) is a grinning face', 'The emoji is a grinning face'),
  ('s', 'Full entries are in the book’s `localbibliography.bib` under the keys given. I found none of these in `literature/` except Stivers et al.; the entries below are read from the bibliography, not checked against the works.', 'Entries as given in the book’s bibliography.'),
  ('s', 'Stivers and colleagues (C02, proposed)', 'Stivers and colleagues (added in the narration; not in the printed chapter)'),
  ('column', 'Sources named in the narration', 1),
 ],
 '05': [],
}

INTERNAL = [r'\bc\d{1,2}\b', r'proposal', r'proposed', r'not verified', r'Not checked', r'not checked', r'literature/', r'I checked',
            r'\bTeX\b', r'snapshot', r'not narrated', r'`[^`\n]*(/|\.\w{2,4}\b)[^`\n]*`', r'candidate erratum', r'\(confirm\)', r'generation input']

def body(chapter):
    s = (AUDIO / f'chapter-{chapter}-2026-10/chapter-{chapter}-scripts.md').read_text()
    ref = s.split('## Written reference\n', 1)[1].split('## Language-generation context\n', 1)[0]
    return ref.split('## Pronunciation proposals')[0].strip('\n') + '\n'

def split_sections(text):
    parts = re.split(r'(?m)^(?=### )', text)
    return parts[0], parts[1:]

def clean(chapter):
    text = body(chapter)
    intro, sections = split_sections(text)
    assert intro.strip().startswith('This material accompanies'), intro[:80]
    sections = [x for x in sections if not x[4:].startswith(DROP_HEADINGS)]
    text = ''.join(sections)
    for before, after in COMMON:
        text = text.replace(before, after)
    # TeX-style quotes `like this' in glosses would render as code spans; only lines with an odd number of backticks
    text = '\n'.join(re.sub(r"`([^`]*?)'", r'‘\1’', l) if l.count('`') % 2 else l for l in text.split('\n'))
    for rule in RULES[chapter]:
        kind = rule[0]
        if kind == 's':
            assert rule[1] in text, (chapter, rule[1][:70])
            text = text.replace(rule[1], rule[2])
        elif kind == 're':
            assert re.search(rule[1], text, re.S), (chapter, rule[1][:70])
            text = re.sub(rule[1], rule[2], text, flags=re.S)
        elif kind == 'section':
            _, old, new, newbody = rule
            pat = re.compile(r'(?ms)^### ' + re.escape(old) + r'\n.*?(?=^### |\Z)')
            assert pat.search(text), (chapter, old)
            text = pat.sub(lambda m: f'### {new}\n\n{newbody}\n\n', text, count=1)
        elif kind == 'column':
            _, heading, idx = rule
            pat = re.compile(r'(?ms)(^### ' + re.escape(heading) + r'\n.*?)(?=^### |\Z)')
            m = pat.search(text); assert m, (chapter, heading)
            def drop(line):
                if not line.startswith('|'): return line
                cells = line.strip().strip('|').split('|')
                del cells[idx]
                return '|' + '|'.join(cells) + '|'
            text = text[:m.start()] + '\n'.join(drop(l) for l in m.group(1).split('\n')) + text[m.end():]
    text = re.sub(r'\n{3,}', '\n\n', text).strip() + '\n'
    return text

def lint(chapter, text):
    hits = []
    for pat in INTERNAL:
        for m in re.finditer(pat, text):
            hits.append((pat, text[max(0, m.start() - 50):m.end() + 50].replace('\n', ' ')))
    return hits

if __name__ == '__main__':
    import sys
    for c in sys.argv[1:] or ['07', '08', '10', '11', '16', '17']:
        t = clean(c)
        h = lint(c, t)
        print(c, len(t), 'chars;', len(h), 'lint hits')
        for pat, ctx in h:
            print('   ', pat, '|', ctx)
