import assert from 'node:assert/strict';
import { writeFile } from 'node:fs/promises';
import { EXERCISES, FUNCTIONS } from '../dist/content.js';
import { fresh, fromTree, edit, check, bracketed, clone, migrateDraft } from '../dist/model.js';
const checks = [], record = (text) => checks.push(text);
const expected = [
  '[AdjP [Mod:AdvP [Head:Adv very]] [Head:Adj happy]]',
  '[PP [Head:P about] [Obj:NP [Head:N it]]]',
  '[AdjP [Mod:AdvP [Head:Adv very]] [Head:Adj happy] [Comp:PP [Head:P about] [Obj:NP [Head:N it]]]]',
  '[Clause [Subj:NP [Head:N I]] [Head:VP [Head:V had] [Obj:NP [Det:NP [Head:N my]] [Head:N breakfast]]]]'
];
for (let i = 0; i < EXERCISES.length; i++) {
  const ex = EXERCISES[i], answer = fromTree(ex.answer, ex);
  assert.equal(bracketed(answer, ex), expected[i]); assert(check(answer, ex).matches);
  record(`Source-tree bracket transcription: ${ex.id}`);
}
const ex = EXERCISES[1]; let doc = fresh(ex);
const apply = (op) => { doc = edit(doc, ex, op).doc; };
apply({ type: 'group', ids: [], category: 'PP' });
apply({ type: 'group', ids: [], category: 'NP' });
apply({ type: 'move', ids: ['n0'], parent: 'n2' });
apply({ type: 'move', ids: ['n3'], parent: 'n2' });
apply({ type: 'move', ids: ['n1'], parent: 'n3' });
apply({ type: 'category', ids: ['n0'], category: 'P' }); apply({ type: 'category', ids: ['n1'], category: 'N' });
apply({ type: 'function', ids: ['n0', 'n1'], function: 'Head' }); apply({ type: 'function', ids: ['n3'], function: 'Obj' });
assert.equal(bracketed(doc, ex), expected[1]); assert(check(doc, ex).matches);
record('Top-down construction produces the same source analysis as bottom-up grouping');
const original = clone(doc);
for (const op of [
  { type: 'move', ids: ['n2'], parent: 'n3' },
  { type: 'move', ids: ['n1'], parent: 'n0' },
  { type: 'category', ids: ['n0'], category: 'NP' },
  { type: 'function', ids: ['n2'], function: 'Subj' },
  { type: 'ungroup', id: 'n0' }
]) { assert.throws(() => edit(doc, ex, op)); assert.deepEqual(doc, original); }
record('Cycles, lexical parents, wrong label kinds, root functions, and word deletion rejected atomically');
const wide = fresh(EXERCISES[3]);
assert.throws(() => edit(wide, EXERCISES[3], { type: 'group', ids: ['n0', 'n2'], category: 'NP' }), /neighbouring/);
assert.equal(Object.keys(wide.nodes).length, 4); record('Grouping cannot silently skip or reorder words');
for (const [func] of FUNCTIONS.filter(([f]) => f !== 'Head')) {
  const draft = fromTree(EXERCISES[0].answer, EXERCISES[0]);
  Object.values(draft.nodes).find((n) => n.kind === 'lexical' && n.word === 0).function = func;
  assert(check(draft, EXERCISES[0]).inconsistencies.some((x) => x.text.includes('A word heads its phrase')));
}
record('Every non-head word function gets the word/phrase principle, not a book-matching verdict');
const mistaken = fromTree(EXERCISES[0].answer, EXERCISES[0]);
Object.values(mistaken.nodes).find((n) => n.kind === 'lexical' && n.word === 1).category = 'V';
assert(check(mistaken, EXERCISES[0]).inconsistencies.some((x) => x.text.includes('AdjP requires an adjective head')));
record('A verb heading an adjective phrase is identified as an internal inconsistency');
const legacy = fromTree(EXERCISES[3].answer, EXERCISES[3]);
for (const n of Object.values(legacy.nodes)) if (n.kind === 'lexical') n.category = n.category === 'N' ? 'Npro' : n.category === 'V' ? 'Vaux' : n.category;
const preserved = clone(legacy), migrated = migrateDraft(legacy, EXERCISES[3]);
assert.deepEqual(legacy, preserved);
assert(check(migrated, EXERCISES[3]).matches);
assert.equal(bracketed(migrated, EXERCISES[3]), expected[3]);
record('Legacy noun and verb subclass labels migrate without changing the saved structure or input');
await writeFile(new URL('./model-checks.json', import.meta.url), JSON.stringify({ checkedAt: new Date().toISOString(), checks }, null, 2) + '\n');
console.log(`${checks.length} model checks passed.`);
