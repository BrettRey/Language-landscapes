#!/usr/bin/env python3
"""Stage the 2026-12-03 Language Landscapes errata (Griffiths reading) on the local website copy.

Inserts rows into personal-website/language-landscapes/errata/index.html in printed-page
order, keeps a backup, and writes the PaperHive comment drafts. Nothing is pushed.
Printed pages were located in the published PDF (MD5 0bb3df22b15868a95f04a51b6bc192de);
PaperHive page = printed page + 22.
"""
from pathlib import Path
import hashlib, json, re
from datetime import datetime, timezone

HERE = Path(__file__).resolve().parent
BOOK = HERE.parents[1]
SITE = BOOK.parents[1] / 'personal/personal-website'
PAGE = SITE / 'language-landscapes/errata/index.html'
PDF = BOOK.parents[1] / 'literature/reynolds_2026_language_landscapes_published.pdf'
ERRATA_URL = 'https://brettreynolds.ca/language-landscapes/errata/'

# (anchor id, printed pages, sort page, HTML body, PaperHive comment)
ENTRIES = [
('p1-objectives', '1', 1,
 '<p>Chapter 1, Learning objectives, sixth item. Replace &ldquo;Understand the concept of lexical categories as prototype-based rather than rule-based&rdquo; with &ldquo;Understand lexical categories as clusters of typical properties, with better and worse members, rather than as definitions&rdquo;. The chapter presents categories through typical properties and better and worse examples; it doesn’t develop prototype theory.</p>',
 'Correction: the sixth objective should read “Understand lexical categories as clusters of typical properties, with better and worse members, rather than as definitions”. The chapter doesn’t develop prototype theory.'),
('p9-converse', '9', 9,
 '<p>&sect;1.2, paragraph after the list of noun properties. Replace &ldquo;note that many of the statements are not commutative (multiplication is commutative but division isn’t; &hellip;)&rdquo; with &ldquo;notice that many of the statements only work in one direction. &lsquo;A word that denotes a person, place, or thing is a noun&rsquo; is close to true, but its reversal, &lsquo;a noun is a word that denotes a person, place, or thing&rsquo;, is false (think of <em>action</em> or <em>beauty</em>). The reversed statement is called the <i>converse</i>, and a statement can be true while its converse is false.&rdquo; Commutativity is a property of operations such as multiplication; the relation between a statement and its reversal is the converse.</p>',
 'Correction: the issue here is converses, not commutativity. “A word that denotes a person, place, or thing is a noun” is close to true, but its converse, “a noun is a word that denotes a person, place, or thing”, is false (action, beauty).'),
('p9-counting', '9', 9,
 '<p>&sect;1.2, after the paragraph ending &ldquo;will be wrong more often than they’re right&rdquo;. Add: &ldquo;Notice what kind of evidence settled that. One counter-example is enough to sink a definition, because a definition claims to hold every time; that’s why the card puzzle sent us hunting for them. A statement with <em>typically</em> or <em>almost</em> in it makes no such claim, so a counter-example can’t sink it. <em>These</em> is plural without being a noun (it’s a determinative), but that doesn’t refute &lsquo;almost any word that is plural is a noun&rsquo;. To test a tendency, you count, as with the figures for <em>the</em>, and you count in the right direction. For spotting nouns, what matters is how often a word after <em>the</em> is a noun, not how often a noun comes after <em>the</em>. These are two different conditional probabilities, and one can be high while the other is low.&rdquo; The card puzzle on p. 4 teaches looking for counter-examples, which refute definitions, but the noun properties listed here are tendencies.</p>',
 'Addition after this paragraph: counter-examples refute definitions, but the noun properties are tendencies, which are tested by counting, in the right direction (how often a word after “the” is a noun, not how often a noun follows “the”).'),
('p21-converses', '21', 21,
 '<p>Chapter 1 summary, bullet beginning &ldquo;Recognizing non-commutativity&rdquo;. Read &ldquo;Recognizing converses in language descriptions&rdquo;, matching the correction on p. 9.</p>',
 'Correction: read “Recognizing converses in language descriptions” (see the correction on p. 9).'),
('p33-word-salad', '33', 33,
 '<p>&sect;2.3, example (2b). Chomsky’s example is <em>Furiously sleep ideas green colorless</em>, not <em>Furiously ideas sleep green colorless</em>. The comparison with Pereira (2000) on p. 34 concerns Chomsky’s string.</p>\n            <p class="paperhive">Chomsky, <em>Syntactic Structures</em>, 2nd edn (De Gruyter Mouton, 2002), p. 15.</p>',
 'Correction: Chomsky’s example (2b) is “Furiously sleep ideas green colorless” (Syntactic Structures, 2002, p. 15).'),
('p34-chomsky-quote', '34', 34,
 '<p>&sect;2.3, paragraph beginning &ldquo;But Chomsky also claims&rdquo;. Replace &ldquo;and they would be &lsquo;equally &ldquo;remote&rdquo; from English [&hellip;] in any statistical model of English&rsquo;&rdquo; with &ldquo;so that &lsquo;in any statistical model for grammaticalness, these sentences will be ruled out on identical grounds as equally &ldquo;remote&rdquo; from English&rsquo;&rdquo;. The printed quotation reverses the order of Chomsky’s two phrases and has &ldquo;of English&rdquo; for &ldquo;for grammaticalness&rdquo;.</p>\n            <p class="paperhive">Chomsky, <em>Syntactic Structures</em>, 2nd edn (De Gruyter Mouton, 2002), p. 16.</p>',
 'Correction: the quotation should read “in any statistical model for grammaticalness, these sentences will be ruled out on identical grounds as equally ‘remote’ from English” (Chomsky 2002: 16).'),
('p34-kallini', '34', 34,
 '<p>&sect;2.3, same paragraph, last sentence. Replace &ldquo;And the success of large language models like ChatGPT shows that language truly is built on statistical regularities (Kallini et al. 2024)&rdquo; with &ldquo;And when Kallini et al. (2024) trained small language models on English and on &lsquo;impossible&rsquo; versions of it (with the words shuffled, reversed, or marked by rules that count word positions), the models learned English more efficiently, against Chomsky’s recent claim that such models can’t tell possible languages from impossible ones.&rdquo; Kallini et al. test what GPT-2 models can learn; they don’t show that language is built on statistical regularities.</p>\n            <p class="paperhive">Kallini, Papadimitriou, Futrell, Mahowald &amp; Potts (2024), &ldquo;Mission: Impossible language models&rdquo;, <em>Proceedings of the 62nd Annual Meeting of the ACL</em>, 14691&ndash;14714, abstract and &sect;1.</p>',
 'Correction: Kallini et al. (2024) don’t show that language is built on statistical regularities. They found that small language models learn English more efficiently than “impossible” versions of it (shuffled, reversed, or with counting rules).'),
('p40-biases', '40', 40,
 '<p>&sect;2.4, paragraph beginning &ldquo;This model frames grammaticality&rdquo;. After &ldquo;despite what many linguists since the 1950s have claimed&rdquo; and its footnote, add: &ldquo;Learners do bring biases to the task, but weak, general ones rather than hard constraints (&sect;20.4.2).&rdquo; This matches the account in &sect;20.4.2.</p>',
 'Addition: learners do bring biases to the task, but weak, general ones rather than hard constraints (see §20.4.2).'),
('p297-guessing', '297', 297,
 '<p>&sect;13.3.2, last paragraph. Replace &ldquo;fluent word recognition for which guessing and inference is no substitute&rdquo; with &ldquo;fluent word recognition, and deliberate guessing is no substitute for it&rdquo;. The point concerns deliberate guessing.</p>',
 'Correction: read “fluent word recognition, and deliberate guessing is no substitute for it”.'),
('p419-recursion', '419', 419,
 '<p>&sect;19.8, paragraph beginning &ldquo;But in practice&rdquo;. Replace the paragraph with: &ldquo;But in practice, there are constraints on recursive embedding, and they depend on where the embedding happens. Relative clauses stacked at the end of the sentence, as in (36a), keep each dependency short, so they stay easy to follow. The trouble comes when one relative clause sits inside another in the middle of the sentence, so that each subject has to wait for its verb, as in <em>The bread the baker the apprentice helped made is delicious</em>. One clause inside another inside a third is likely to exceed most speakers’ working memory (&sect;20.3.2), especially in spoken language, where the hearer doesn’t have the luxury of backtracking.&rdquo; In the next paragraph, replace &ldquo;highly complex structures like those in (36)&rdquo; with &ldquo;long chains like those in (36)&rdquo;. As printed, the paragraph puts the difficulty in depth of embedding as such; &sect;20.3.2 (p. 435) and &sect;20.4.3 (p. 440) put it in centre embedding and note that right-branching structures ease processing.</p>',
 'Correction: stacked relatives like (36a) are easy to follow; the processing difficulty comes from centre embedding (“The bread the baker the apprentice helped made is delicious”), as §20.3.2 says.'),
('p420-36b', '420', 420,
 '<p>&sect;19.8, paragraph beginning &ldquo;One practical tip&rdquo;. &ldquo;(36c)&rdquo; should read &ldquo;(36b)&rdquo;; the analysis that follows is of (36b).</p>',
 'Correction: “(36c)” should read “(36b)”.'),
('p438-pled', '438', 438,
 '<p>&sect;20.4.2, first bullet. Replace &ldquo;(as with English verbs moving from <em>clomb</em> and <em>pled</em> to <em>climbed</em> and <em>pleaded</em>)&rdquo; with &ldquo;(as with English <em>clomb</em> giving way to <em>climbed</em>)&rdquo;. <em>Pled</em> and <em>pleaded</em> have coexisted for centuries, and <em>pled</em> is standard in American English, so the pair isn’t a clear case of regularization.</p>\n            <p class="paperhive">See <a href="https://www.grammarphobia.com/blog/2021/05/plead-pleaded-pled.html" target="_blank" rel="noopener noreferrer">Grammarphobia, &ldquo;Plead, pleaded, pled&rdquo;</a> (7 May 2021), which cites the OED and Merriam-Webster’s usage note.</p>',
 'Correction: drop pled/pleaded as an example of regularization. The two forms have coexisted for centuries, and pled is standard in American English.'),
]

def first_page(pages: str) -> float:
    m = re.match(r'\s*(\d+)', pages)
    return float(m.group(1)) if m else 0.0  # roman numerals (front matter) sort first

def main():
    assert hashlib.md5(PDF.read_bytes()).hexdigest() == '0bb3df22b15868a95f04a51b6bc192de'
    html = PAGE.read_text()  # read the live website copy; never written by this script
    for e in ENTRIES:
        assert f'id="{e[0]}"' not in html, f'already applied: {e[0]}'
    backup = HERE / 'errata-before-2026-12.html'
    backup.write_text(html)
    row_re = re.compile(r'        <tr(?: id="[^"]*")?>\n          <td>([^<]*)</td>')
    for key, pages, sort_page, body, _ in ENTRIES:
        row = f'        <tr id="{key}">\n          <td>{pages}</td>\n          <td>\n            {body}\n          </td>\n        </tr>\n'
        pos = None
        for m in row_re.finditer(html):
            if first_page(m.group(1)) > sort_page:
                pos = m.start()
                break
        if pos is None:
            pos = html.index('      </tbody>')
        html = html[:pos] + row + html[pos:]
    staged = HERE / 'errata-staged-2026-12.html'
    staged.write_text(html)  # copy to the website only after Brett approves
    lines =['# PaperHive comments, Language Landscapes errata 2026-12-03',
             '<!-- SUMMARY: Draft PaperHive annotations for the 12 errata staged 2026-12-03 · status: drafted, not posted · updated: 2026-12-03 -->', '',
             'Document: https://paperhive.org/documents/items/RQoNF1JI8sA3 (PaperHive page = printed page + 22).', '']
    for key, pages, sort_page, _, comment in ENTRIES:
        ph = int(sort_page) + 22
        lines += [f'## Printed p. {pages} / PaperHive p. {ph} ({key})', '',
                  f'{comment} Details: {ERRATA_URL}#{key}', '']
    (HERE / 'paperhive-comments.md').write_text('\n'.join(lines))
    (HERE / 'staging.json').write_text(json.dumps(dict(
        staged_at=datetime.now(timezone.utc).isoformat(), target=str(PAGE), staged=str(staged),
        entries=[e[0] for e in ENTRIES], pdf_md5='0bb3df22b15868a95f04a51b6bc192de',
        staged_sha256=hashlib.sha256(staged.read_bytes()).hexdigest()), indent=2))
    print('Staged', len(ENTRIES), 'entries in', staged, '(website untouched)')

if __name__ == '__main__':
    main()
