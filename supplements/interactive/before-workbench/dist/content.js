// Teaching content is kept here so it can be reviewed independently of the interface.
// Examples: Chapter 4, sec:distinguishing-pps-advps and sec:likebefore;
// know with complements: Chapter 5, sec:verb-complementation, ex:know-comps;
// complementless know: Oxford Advanced Learner’s Dictionary, know, sense 1.
// Scope corrections: ideation-2026-10-03/approved-errata.txt, Chapter 4.
export const CONTENT = {
  version: 1,
  analyses: [
    { id: 'shared', title: 'One preposition, several complement patterns', description: 'Before remains a preposition with an NP, with a clause, or with no complement.' },
    { id: 'split', title: 'Different categories according to complement', description: 'Preposition with an NP; subordinating conjunction with a clause; adverb with no complement.' },
    { id: 'open', title: 'I’m still weighing the two accounts', description: 'I can identify a useful observation without settling the analysis yet.' }
  ],
  evidence: [
    { id: 'complements', letter: 'A', title: 'The dictionary’s three labels',
      examples: [
        { text: 'before dinner', focus: 'before', classification: 'Preposition', note: 'NP complement' },
        { text: 'before he arrives', focus: 'before', classification: 'Subordinating conjunction', note: 'Clause complement' },
        { text: "I've seen it before", focus: 'before', classification: 'Adverb', note: 'No complement' }
      ],
      prompt: 'This account changes the category with the complement pattern. Compare what happens with the verb know.',
      comparison: {
        title: 'One verb, three complement patterns',
        introduction: '_Know_ is an undisputed verb in all three uses. The last example is a reply to “You’ve got a flat tyre.”',
        examples: [
          { text: 'I know your name.', focus: 'know', note: 'NP complement' },
          { text: 'I know that you study grammar.', focus: 'know', note: 'Clause complement' },
          { text: 'I know.', focus: 'know', note: 'No complement' }
        ],
        prompt: 'The verb category stays the same across these complement differences. What would justify treating the differences in before as changes of category?'
      },
      attachLabel: 'Use the complement patterns',
      claims: [
        { id: 'options', text: 'One head can have different complement options.' },
        { id: 'categories', text: 'The differences support assigning different categories.' },
        { id: 'open', text: 'Both accounts can describe these observations.' }
      ]
    },
    { id: 'modification', letter: 'B', title: 'The modifiers pattern differently',
      introduction: '_Quickly_ is an uncontroversial adverb (Adv). Its modifier pattern provides a comparison for _before_, whose category is under discussion.',
      examples: [
        { text: 'right before lunch', focus: 'before', note: 'Possible in the intended reading' },
        { text: 'very before lunch', focus: 'before', bad: true, note: 'Unacceptable in that reading' },
        { text: 'very quickly', focus: 'quickly', note: 'Possible' },
        { text: 'right quickly', focus: 'quickly', bad: true, note: 'Unacceptable in the reading compared here' }
      ],
      prompt: 'How does this contrast bear on the category of before?',
      attachLabel: 'Use the modification contrasts',
      claims: [
        { id: 'pattern', text: 'Before resembles the preposition pattern.' },
        { id: 'local', text: 'This evidence concerns the use with an NP complement.' },
        { id: 'open', text: 'I need to relate this contrast to the other uses.' }
      ]
    }
  ],
  reasons: [
    { id: 'decisive', text: 'The complement type decides the category.' },
    { id: 'tally', text: 'Several matching properties add up to a category.' },
    { id: 'connection', text: 'One head allows different complements; other patterns help establish its category.' },
    { id: 'split', text: 'Different categories can still share properties, but those similarities need an account.' },
    { id: 'open', text: 'These observations leave a choice between analyses.' }
  ],
  feedback: {
    decisive: { title: 'Compare the verb patterns', text: 'Know remains a verb with an NP complement, a clause, or no complement. Complement changes therefore don’t automatically require category changes. To support the dictionary’s labels for before, explain what warrants treating it differently. The verb comparison leaves before’s particular category open; the modification contrast provides further evidence.', question: 'What evidence beyond complement type supports the category changes in your account?' },
    tally: { title: 'Connect the observations', text: 'A list of matches leaves their relationship unexplained. A shared prepositional head with different complement options connects the three uses structurally. The modification contrast gives further evidence about the head’s category. These contributions are different; counting them doesn’t tell us how they fit together.', question: 'Which relationship can your analysis explain, beyond listing the observations?' },
    connection: { title: 'A connection, with further support', text: 'Know shows how all three complement patterns can occur within one category. That makes a shared head with different complements a useful account to consider for before. The modification contrast then bears on which category that head belongs to. It doesn’t yet show how the complementless use behaves in another setting.', question: 'What would strengthen or complicate the case when no complement follows before?' },
    split: { title: 'Make the category differences informative', text: 'Assigning different categories needn’t make the uses unrelated words. The account still needs to explain their shared behaviour and what the category changes let us expect. The examples in B concern before with an NP complement; another setting can help assess the complementless use.', question: 'What pattern would make the category distinctions useful here?' },
    open: { title: 'Turn the uncertainty into a comparison', text: 'Both analyses can describe the three complement patterns. The modification contrasts add a different kind of evidence. To develop the case, ask where the competing category assignments lead to different expectations, or where one needs an additional restriction.', question: 'How would you expect complementless before to behave in a further setting?' }
  },
  claimFeedback: {
    'complements:options': 'Know retains its verb category across all three complement patterns. The comparison shows that a complement difference needn’t mean a category difference. Further evidence is needed to decide whether before has one category and, if so, which one.',
    'complements:categories': 'The complement differences are clear, but the same three patterns leave know in the verb category. Explain what additional evidence warrants category changes for before, and how the similarities across its uses are accommodated.',
    'complements:open': 'Both accounts can describe before’s complement patterns. The examples with know show that complement differences alone don’t require category changes, while leaving the particular analysis of before to further evidence.',
    'modification:pattern': 'In the book’s intended readings, this contrast resembles the preposition pattern. It adds support to a category analysis; it isn’t a definition of preposition.',
    'modification:local': 'The displayed modification examples use before with an NP complement. Evidence about its use without a complement would extend the comparison.',
    'modification:open': 'You’ve identified a useful gap: how much of this pattern travels across the different uses? The next setting examines the complementless use.'
  },
  missingEvidence: {
    complements: 'Your case currently uses the complement patterns. Consider what the modification contrast adds before relying on this family alone.',
    modification: 'Your case currently uses modification. Relate that contrast to the three complement patterns before extending it to the other uses.'
  },
  conflictingReason: 'Your selected account and reason point in different directions about whether the category changes. Clarify which claim you want to keep.',
  expectations: [
    { id: 'fits', title: 'I expect before to fit this function', description: 'Its behaviour should resemble these PPs.' },
    { id: 'does-not-fit', title: 'I expect before not to fit this function', description: 'Its behaviour should resemble typical AdvPs.' },
    { id: 'open', title: 'My account leaves this open', description: 'I need more evidence before making that prediction.' }
  ],
  comparison: [
    { text: 'The power remained off', focus: 'off' },
    { text: 'Is he in?', focus: 'in' }
  ],
  reveal: [
    { text: 'that was before', focus: 'before', note: 'Possible as a complete utterance' },
    { text: 'that was probably', focus: 'probably', bad: true, note: 'Unacceptable as a complete utterance in the intended reading' }
  ],
  expectationFeedback: {
    fits: { title: 'The observed pattern fits your expectation', text: 'Before can function here as the head of a predicative-complement PP. Probably cannot fill that role in the intended comparison. This extends the evidence beyond the complement and modification patterns you began with. It supports the shared-preposition account, without making one frame decisive.' },
    'does-not-fit': { title: 'This setting challenges your expectation', text: 'The book allows that was before as a complete utterance in the intended reading. Your expectation didn’t hold here. You can revise the category analysis or explain the distribution within a more differentiated account. Keep the failed expectation visible: a revised claim is a new claim.' },
    open: { title: 'There is now another property to account for', text: 'Before patterns with the PPs in this comparison, while probably doesn’t. That adds support for grouping before with prepositions. Consider whether the account with different categories can explain the same pattern, and what extra distinctions it would need.' }
  },
  annotations: [
    { label: 'The analysis', text: 'I favour one prepositional head with several complement options.' },
    { label: 'What it connects', text: 'The NP, clause, and complementless patterns are different ways that head combines with dependents. The comparison with know shows that complement differences needn’t change lexical category. It gives us a reason to consider a shared category for before; the other evidence supports identifying that category as preposition.' },
    { label: 'What supports the category', text: 'The right/very contrast groups before with the preposition pattern. Its predicative-complement use supplies further distributional evidence, in a setting where probably patterns differently.' },
    { label: 'What remains open', text: 'These examples don’t establish that every preposition has every option, explain the origin of every association, or rule out every account with different categories. Such an account would need to explain the recurring similarities too.' }
  ],
  sources: [
    'The starting labels summarize the traditional dictionary account discussed in Chapter 4. The activity compares that account with the book’s analysis of a preposition with different complement options.',
    'Examples and analyses: Language Landscapes, Chapter 4, “Distinguishing preposition phrases from adverb phrases: Key syntactic differences” and “The problem of words like before”.',
    { text: 'The NP and clause examples with know are from Chapter 5, “Verb complementation” (ex:know-comps). The complementless reply is from the Oxford Advanced Learner’s Dictionary, know, sense 1, which lists both transitive and intransitive uses. These examples illustrate variation within one verb’s complement patterns; they don’t by themselves establish the category of before.', url: 'https://www.oxfordlearnersdictionaries.com/definition/english/know_1', label: 'See the dictionary entry for know.' },
    'The modification contrasts use the chapter’s intended meanings and variety. A different reading or variety can change a judgment. In particular, the approved correction to just carefully requires holding the meaning of just constant; no example with just is used as a decisive diagnostic here.',
    'The examples with was are compared as complete utterances in the intended readings, rather than as fragments completed by an unspoken verb phrase.',
    'Preposition is a word category; predicative complement is a function. A PP can consist of its head alone. The case concerns these English uses, not every preposition or every language.',
    'The feedback and annotated account were written for this activity. They respond to your selected reasons. Your prose remains yours to compare and revise.'
  ]
};
