<!-- ch06-trees.md · deck source for the Language Landscapes instructor slides
     Chapter 6: Syntax trees
     Source of truth for content: chapters/06 trees.tex (all linguistic examples verbatim; every rendered tree verified against the chapter's figure PDFs)
     Build target: ch06-trees.html (this folder); later PDF/PPTX builds work from this file.
     Colour semantics (design-tokens.md): green #1b9e77 = category · orange #d95f02 = function.
     Italic examples use _underscores_; <u> marks the focused string inside a mention; trees are indented outlines with → collapsing single-child chains. -->

## Chapter 6 · Syntax trees

**Language Landscapes**
_The ESL teacher's guide to how English works_

Brett Reynolds

Textbooks in Language Sciences 19 · CC BY 4.0

Notes: Instructor deck for Chapter 6. In the HTML build: arrow keys or click to navigate, S toggles these notes, and browser print gives a clean landscape PDF. The book is free to download at https://langsci-press.org/catalog/book/555.

---

## Learning objectives

- Read and interpret syntax trees to understand sentence structure
- Identify heads, dependents, and their functional relationships in tree diagrams
- Construct syntax trees for simple and complex phrases using top-down and bottom-up approaches
- Apply constituency tests (coordination, pro-form replacement, ellipsis, preposing) to identify phrase boundaries
- Use syntax trees to disambiguate structurally ambiguous sentences
- Recognize the pedagogical value of visual representation in grammar analysis

Notes: These are the chapter's objectives, verbatim. The spine of the hour is reading and drawing: everything else (constituency tests, disambiguation, the seven checks) serves those two skills.

---

## What a syntax tree is

> "Syntax trees are diagrams that represent the hierarchical structure of sentences, showing how words combine into phrases, and phrases into larger units."

- "While you likely won't use these diagrams directly in your ESL classroom, understanding them will deepen your grasp of English syntax and sharpen your ability to analyse language structures."
- The chapter covers: how to read trees, how to construct them, how trees clarify ambiguous sentences, and their pedagogical value for language teachers.

Notes: The chapter places trees in the book's sequence: words, phrases, and functions so far; trees are the tool that shows how they combine. Reassure teachers up front that the trees are for them, not for their students; the payoff is a sharper eye for structure.

---

## A first tree

Figure 6.1, verified node for node:

  Clause
    Subj:NP → Head:N<sub>pro</sub> → _it_
    Head:VP
      Head:V<sub>aux</sub> → _is_
      Comp:NP
        Det:DP → Head:D → _a_
        Head:N → _tree_

Reading it from the bottom right:

- _tree_: Head:N, "a noun functioning as the head of something", here the head of a noun phrase (NP).
- _a_: Head:D. "D is short for determinative (the category)." It heads a DP, and "this determinative phrase functions as the determiner (Det) for the NP with the head noun _tree_."
- _is_: a verb with the subscript aux, "indicating its special categorization as an auxiliary verb (one of the small group that has the NICER properties)". It heads the VP, which also contains a complement (Comp).
- _it_: a noun with the subscript pro, "indicating it's a pronoun". It heads the NP functioning as the subject (Subj).
- "The entire structure is labeled as a clause, which is the highest level of this tree."

Notes: Walk it bottom-up and right to left, as the chapter does. The check-your-understanding box asks students to trace _tree_, _is_, and _it_ upward: the word's category, its function, the phrase it heads, and that phrase's function in the larger structure. The NICER properties of auxiliary verbs are covered in the auxiliaries section of the book.

---

## Syntax trees, a solar system metaphor

**The solar system** (see Figures 6.2 and 6.3 in the chapter)

- "The central entity is the Sun, which serves as the 'head' of the system. Everything else, from planets to dust, depends on the Sun, making them 'dependents.'"
- The Sun belongs to the star category; this star functions as the head of the solar system.
- Jupiter, Earth, Venus, etc. each head a planetary system (PlanSys); those systems are dependents (Dep) in the solar system, and moons and rings are dependents within them.
- Bigger still: "our solar system is a dependent within the larger galaxy, which has its own head: a supermassive black hole."

**A verb phrase**

- "Just as the Sun is the head of the solar system, the verb (e.g., _give_) is the head of a verb phrase. Without the verb _give_, the connection between _the dog_ and _his dinner_ is lost."
- _Give_ is the head of the VP; _the dog_ and _his dinner_ are NP objects: "objects, a subtype of complement, which, in turn, is a kind of dependent."
- Inside _the dog_: the noun _dog_ is the head and the determinative _the_ is the determiner. Inside _his dinner_: _dinner_ is the head and the pronoun _his_ is the determiner.

Notes: The chapter's practice box applies the metaphor to _The students read difficult books_: what is the "sun" (head) of the whole sentence, what are the "planets" (major dependents), and within _difficult books_, what is the head and what is the dependent? There's no printed key for the practice boxes, so run it as discussion.

---

## Why syntax trees?

"Syntax trees are visual models of the relations between words and phrases in larger constructions. They are common in linguistics, but they are rarely used in language teaching." And: "I'm not employing trees in this book so that you can use them in your teaching."

1. Better learning through dual-encoding: "There is good evidence that multi-modal learning is more effective than learning that takes place in a single modality" (Ginns 2005).
2. Brevity and clarity: "it takes a paragraph or more to describe the information set out in a simple syntax tree, and the explanation is often much harder to understand."
3. Explicitness: "When you draw a tree, you take an explicit position on the categories of words and phrases, along with their functional relationships." … "With trees, it is obvious when the analysis is correct."
4. Practice with explicit feedback: "mastery is achieved through deliberate practice" (Ericsson, Krampe & Tesch-Römer 1993). The cycle: attempt → explicit feedback → reflection → attempt. Trees give quick, accurate feedback against the answer key.

Notes: The chapter's own bottom line: "we are employing trees because they are an extremely effective tool for learning syntax and for demonstrating that learning." Prose descriptions tend to be vague, so "it's much easier in prose to fool yourself into thinking that you've understood when you haven't."

---

## Marking particular dependents · _Who helped you?_

See Figure 6.4 in the chapter: it "can be interpreted as a single tree or as a combination of three smaller trees, distinguishable by their colours: one black, one orange, and another black."

- _helped_: "Its verb status is evident from its past-tense form, a feature exclusive to verbs." It heads the VP, and "The VP, in turn, is the head of the whole clause."
- _you_: an NP in a VP, "and it's you who is being helped". Passive check: in _you were helped_, _you_ becomes the subject. "All of which is to say, it has all the characteristics of an object."
- _who_: "an NP at the start of a clause", denoting the person doing the helping. "It's not really the topic, and we can't check agreement because the verb is not present tense, but it seems like _who_ must be the subject."

Notes: The style aside is worth passing on: trees in this style appear in CGEL and in _A student's introduction to English grammar_ (Huddleston, Pullum & Reynolds 2022). Students searching online should include CGEL in the query; "Otherwise, you could end up with something rather different."

---

## A top-down example · _I had my breakfast_

Start at the top and work down and left to right (the chapter shows the build in six snapshots):

1. "Since this is a clause, we put that at the top": Clause.
2. _I_ is a subject NP, on a branch sloping down and to the left. "The function goes above the category, so Subj: goes on the first line and NP below it."
3. "This NP needs a head", labeled Head:N<sub>pro</sub>; then add _I_.
4. "Add the Head:VP on a rightwards sloping branch from the Clause."
5. "This VP has a head:V, which terminates in _had_."
6. Add the object NP _my breakfast_, "with its Det:DP _my_ and Head:N _breakfast_."

"Some people prefer to start with the sentence at the bottom of the page and work up through the lexical category head, the phrasal category and its function, etc. Play with both ways and see what works for you."

Notes: The try-it-yourself box assigns _She likes chocolate_: start with Clause at the top, then work left to right. The chapter's reminders: subject NP on the left, Head VP on the right, each phrase needs its own head, and every word sits at the bottom of a branch.

---

## Some trees · _happy_, _very_, _very happy_

  AdjP → Head:Adj → _happy_

  AdvP → Head:Adv → _very_

  AdjP
    Mod:AdvP → Head:Adv → _very_
    Head:Adj → _happy_

- "As always, the top node is a phrasal category." And in the first two trees, "There's no function because functions are relational, and this AdjP is not in a relation."
- In _very happy_, the AdvP is now in a relation in the AdjP, "so it has a function. Its function in the AdjP is Modifier."

Notes: This is "the basis of all trees". The chapter repeats the top-node sentence almost word for word at each tree, on purpose: by the third one, readers can finish it themselves. Before moving on, it has readers draw _about_, _it_, and _about it_ unaided.

---

## Recursion · _about it_, _very happy about it_

  PP
    Head:P → _about_
    Obj:NP → Head:N<sub>pro</sub> → _it_

  AdjP
    Mod:AdvP → Head:Adv → _very_
    Head:Adj → _happy_
    Comp:PP
      Head:P → _about_
      Obj:NP → Head:N<sub>pro</sub> → _it_

- In _very happy_ the Head was on the right; here it's on the left. "There's no rule about which side the Head goes on. It depends on which dependents we find."
- The NP in the PP: "Its function in the PP is Complement. (More specifically, it is an object.)"
- In _very happy about it_, "there is a complement inside a complement. This property of being able to put one thing inside a thing of the same kind is called recursion (or 'nesting')."
- "It is the reason you can say _the dog that chased the cat that ate the rat that lived in the house that Jack built_, and also the reason you probably shouldn't."

Notes: The full tree is Figure 6.11 in the chapter, and it's assembled entirely from pieces already drawn: the AdjP of Figure 6.7 plus the PP of Figure 6.10, with the PP now carrying the function Complement.

---

## Identifying constituents

"Constituents are groups of words that function as a single unit within the phrase structure."

Base sentence: _My well-meaning aunt gave all her loyalty cards to the kind man who helped you._

| Test | The idea | Applied |
| Coordination | "If a group of words can be coordinated (joined with a conjunction like _and_ or _or_) with a similar group, it's likely a constituent." | _…gave all her loyalty cards <u>to the kind man who helped you</u> and <u>to the woman at the counter</u>._ |
| Pro-form replacement | "If a group of words can be replaced by a single pro-form (like _he_, _it_, _there_), or _do so_, it's likely a constituent." | _My well-meaning aunt gave <u>them</u> to the kind man who helped you._ |
| Ellipsis | "If a group of words can be omitted without making the sentence ungrammatical (and the meaning remains clear), it's likely a constituent." | _…and her friend did too_, omitting _gave all her loyalty cards to the kind man who helped you._ |
| Dislocation (preposing) | "If a group of words can be moved to the beginning of a sentence without rendering it ungrammatical, it's likely a constituent." | _<u>To the kind man who helped you</u>, my well-meaning aunt gave all her loyalty cards._ |

Notes: "By applying these tests, you can determine how to break down the sentence into its constituent parts before drawing your syntax tree." Note the hedging in every definition: each test says "likely a constituent"; the tests are evidence, not verdicts.

---

## Activity: constituency testing

From the chapter's practice box:

"Apply the constituency tests to this sentence: _The teacher explained the difficult concept clearly_. Test whether _the difficult concept_ is a constituent by trying:"

1. Coordination: _…explained <u>the difficult concept</u> and <u>the easy one</u>_
2. Pro-form replacement: _…explained <u>it</u>_
3. Can it be moved to the front?
4. Can it be omitted in ellipsis?

Notes: The chapter prints no answer key for its practice boxes, so run this as guided discussion: have students apply each test aloud and judge the results against the four definitions on the previous slide. A natural follow-up is to draw the tree and then verify it with the seven checks coming next.

---

## Checking tree structure

"After you draw a tree, you should complete the following seven checks."

1. The very top label is a phrasal category (e.g., Clause, VP, NP, etc.) with no function.
2. No matter how many branches go down from that label, one and only one is labeled Head.
3. At the very bottom of each branch, there is a single word (e.g., _jump_, _ball_, _the_, etc.).
4. If you trace that branch up from that word, you run into a label that says Head:X.
5. That X is a lexical category (e.g., N, V, Adj, D, etc.), not a phrasal category.
6. If you follow that branch up, the next label is Function:XP (e.g., Subj:NP, Mod:AdvP, Head:VP, etc.).
7. This is true all the way up until the very top label, which doesn't include a function (see 1).

Notes: The chapter then says: "Try these checks on Figures 6.1 and 6.3. It's possible, though unlikely, that I introduced an error there." Its self-assessment box asks readers to confirm they can read a tree bottom to top, identify heads and dependents, explain why we use function labels, apply at least two constituency tests, and run this checklist.

---

## More trees · from _We won_ to triangles

  Clause
    Subj:NP → Head:N<sub>pro</sub> → _we_
    Head:VP → Head:V → _won_

- "Despite not calling it a 'Clause Phrase', it is still a phrasal unit, consisting of a Head and any dependents."
- Change _won_ to the auxiliary verb _are_ and add the complement _very happy about it_ (Figure 6.13): the AdjP is the one built earlier. "The only difference is that there it wasn't in a relation, so it had no function label. Now it is the Complement of the VP, and its label reflects that."
- "Sometimes, linguists will use a triangle (or a 'coat hanger') when they don't want to show the internal detail, usually because they don't have room on the page or because they want to focus on something else in the tree." (Figure 6.14)

Notes: _We are very happy about it_ is the payoff of the building-blocks approach: a clause assembled from trees the reader has already drawn. The triangle version replaces the whole AdjP with a coat hanger, and nothing else in the tree changes.

---

## Disambiguating with trees

_Sherlock saw the man <u>with the binoculars</u>_

- "Out of context, this is ambiguous between a sighting via the binoculars and a sighting of a man equipped with the binoculars." (The chapter's cartoon, Figure 6.15, shows both scenes.)
- "A clause can be ambiguous, but a tree will usually disambiguate it by showing the structure."
- Figure 6.16a: "the PP _with the binoculars_ is a modifier in the VP; it explains how the seeing was accomplished."
- Figure 6.16b: "the PP _with the binoculars_ is a modifier in the NP; it tells us about the man."

Notes: The practice box assigns _I saw the student with the telescope_: draw two trees, one where I used a telescope to see the student and one where the student had a telescope, and ask where the PP _with the telescope_ attaches in each. Same structure as the Sherlock pair, so Figure 6.16 is the model.

---

## Do we need the function labels?

- "Many linguists label only the categories, not the functions." Less cluttered, "but for language teachers, it's useful to be able to state the function of each constituent."
- Compare _Brett and Michael, try harder_ with _Brett and Michael try harder_. "The first one is an instruction to Brett and Michael, who have, it seems, been slacking off. The second is a positive statement about Brett and Michael's work ethic."
- "If you avoid the function labels, the two sentences would have the same tree" (Figure 6.17).
- With function labels (Figure 6.18), _Brett and Michael_ is a subject in one reading and an adjunct in the other: "Adjunct is a function we haven't talked about yet, but it means roughly something that is stuck on. In this case it's calling out to Brett and Michael, like saying 'hey'."

Notes: This is the chapter's argument that functions carry meaning that categories alone miss: two identical category-only trees, two very different sentences. The adjunct function gets its full treatment later in the book.

---

## Some terminological issues

- You'll meet "adverbial", "adverb phrase", or "adverb clause" "when there isn't a single adverb to be found": for many grammarians, anything answering "when", "where", "why", or "how" is adverbial. "They're not wrong."
- "Terminology is arbitrary. There's no inherently correct term." We could call determiners specifiers, or articles, markers, spoons, category 6. "We could even call them Steve."
- BUT. "While the label does not matter, the way we constitute the category does."
- By the semantic definition, _my birthday_ is "adverbial". So are _Toronto_, _reasons_, and _with binoculars_. "But these things just don't go together. They don't make a coherent set, and you can't teach anybody anything useful about grammar by lumping them together."
- "Terms are just labels, and any label will work in principle. But categories matter. They tell us about the world."

Notes: The footnotes are worth a mention: eccentric labels defeat communication ("Recall the discussion of standards", Chapter 2), and "Steve" links to the naming-the-aurora video. The closing line: "trying to make sense of badly constructed categories just makes life harder for everyone."

---

## Key terms · read the chapter

**Categories**: noun · pronoun · verb · auxiliary verb · adjective · adverb · preposition · determinative · NP · VP · AdjP · AdvP · PP · DP · Clause

**Functions**: head · dependent · subject · determiner · modifier · complement · object · adjunct

**And**: syntax tree · constituent · constituency tests · recursion · triangle ("coat hanger")

> "Every node forces a commitment: this word belongs to this category, this phrase serves this function, and the result is either right or visibly wrong."

Chapter 6 sections: Introduction · A first tree · Syntax trees, a solar system metaphor · Why syntax trees? · Composing your trees · More trees · Disambiguating with trees · Do we need the function labels? · Some terminological issues · Summary

Download the book (free, CC BY 4.0): https://langsci-press.org/catalog/book/555

Notes: The summary's closing advice: "The next time a student's sentence puzzles you, sketch the tree. The structure will show you where the difficulty is, often before you've finished drawing." Left for the chapter itself: the epigraph, the six top-down build snapshots, the Sherlock cartoon, and the full trees for _Who helped you?_ and the Brett-and-Michael pair.
