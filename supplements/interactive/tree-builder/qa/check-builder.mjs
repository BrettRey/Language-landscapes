import assert from 'node:assert/strict';
import { readFile, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { EXERCISES } from '../dist/content.js';
import { bracketed, check, parents, leaves } from '../dist/model.js';
const require = createRequire(import.meta.url);
const { chromium } = require('/Users/brettreynolds/projects/LLM-CLI-projects/tools/roughdraft-local/node_modules/@playwright/test');
const qa = dirname(fileURLToPath(import.meta.url)), { url } = JSON.parse(await readFile(resolve(qa, 'preview.json')));
const KEY = 'language-landscapes:tree-builder:v1';
const browser = await chromium.launch();
const context = await browser.newContext({ viewport: { width: 1512, height: 1100 }, permissions: ['clipboard-read', 'clipboard-write'] });
const page = await context.newPage(), checks = [], errors = [];
page.on('pageerror', (error) => errors.push(error.message));
const record = (name) => checks.push(name);
const saved = () => page.evaluate((key) => JSON.parse(localStorage.getItem(key)), KEY);
const currentDoc = async () => { const s = await saved(); return s.drafts[s.current].doc; };
async function clear() { if (await page.locator('#clear-selection').isEnabled()) await page.locator('#clear-selection').click(); }
async function select(id) { await page.locator('#multi-select').uncheck(); await clear(); await page.locator(`#node-${id}`).click(); }
async function setFunction(id, value) { await select(id); await page.locator(`[data-palette="function"][data-value="${value}"]`).click(); }
async function group(ids, category) {
  await clear(); await page.locator('#multi-select').check();
  for (const id of ids) await page.locator(`#node-${id}`).click();
  const before = await currentDoc();
  await page.locator(`[data-palette="phrase"][data-value="${category}"]`).click();
  const after = await currentDoc();
  const created = Object.keys(after.nodes).find((id) => !before.nodes[id]);
  assert(created, `Created ${category}: ${await page.locator('#instruction').innerText()}`);
  return created;
}
async function drag(source, target) {
  await source.scrollIntoViewIfNeeded(); await target.scrollIntoViewIfNeeded();
  const a = await source.boundingBox(), b = await target.boundingBox();
  assert(a && b, 'Both drag endpoints are visible');
  await page.mouse.move(a.x + a.width / 2, a.y + a.height / 2); await page.mouse.down();
  await page.mouse.move(b.x + b.width / 2, b.y + b.height / 2, { steps: 12 }); await page.mouse.up();
  await page.waitForTimeout(280);
}
async function build(ex) {
  for (let i = 0; i < ex.words.length; i++) {
    const find = (n) => n.kind === 'lexical' ? n.word === i ? n : undefined : n.children.map(find).find(Boolean);
    await select(`n${i}`); await page.locator(`[data-palette="lexical"][data-value="${find(ex.answer).category}"]`).click();
  }
  async function visit(n) {
    if (n.kind === 'lexical') return `n${n.word}`;
    const children = []; for (const child of n.children) children.push(await visit(child));
    const id = await group(children, n.category);
    for (let i = 0; i < children.length; i++) await setFunction(children[i], n.children[i].function);
    return id;
  }
  await visit(ex.answer); await clear();
  assert(check(await currentDoc(), ex).matches, 'UI-built analysis matches source structure');
  await page.locator('#check').click();
  assert((await page.locator('#feedback').innerText()).includes('Your connections match'));
  record(`Build, label, group, and check: ${ex.id}`);
}
try {
  await page.goto(url); await page.locator('#node-n0').waitFor();
  assert.equal(await page.locator('#worked').isVisible(), false); record('Worked answer starts concealed');
  await page.screenshot({ path: resolve(qa, 'desktop-initial.png'), fullPage: true });
  await drag(page.locator('[data-palette="lexical"][data-value="Adv"]'), page.locator('[data-node-id="n0"].tree-word'));
  assert.equal((await currentDoc()).nodes.n0.category, 'Adv'); record('Real pointer drag assigns a lexical category to a word');
  await page.locator('#undo').click(); assert.equal((await currentDoc()).nodes.n0.category, '');
  await page.locator('#redo').click(); assert.equal((await currentDoc()).nodes.n0.category, 'Adv'); record('Undo and redo preserve category edits');
  for (const ex of EXERCISES) {
    await page.locator(`[data-example="${ex.id}"]`).click();
    await build(ex);
    const before = await currentDoc();
    await page.reload(); assert.deepEqual(await currentDoc(), before); record(`Draft restored: ${ex.id}`);
    await page.locator('#show-worked').click(); assert(await page.locator('#worked').isVisible());
    assert.deepEqual(await currentDoc(), before); record(`Worked comparison preserves reader tree: ${ex.id}`);
    await page.locator('#copy-brackets').click();
    assert.equal(await page.evaluate(() => navigator.clipboard.readText()), bracketed(before, ex)); record(`Bracket export: ${ex.id}`);
    const downloadPromise = page.waitForEvent('download'); await page.locator('#export-svg').click();
    const download = await downloadPromise; await download.saveAs(resolve(qa, `${ex.id}-export.svg`));
    const markup = await readFile(resolve(qa, `${ex.id}-export.svg`), 'utf8');
    assert(await page.evaluate((s) => !new DOMParser().parseFromString(s, 'image/svg+xml').querySelector('parsererror'), markup));
    assert(markup.includes(`<desc>${bracketed(before, ex)}</desc>`)); record(`Valid SVG with structural description: ${ex.id}`);
    if (ex.id === 'my-breakfast') {
      await page.screenshot({ path: resolve(qa, 'desktop-worked.png'), fullPage: true });
      await page.locator('#hide-worked').click();
      const myNP = Object.values(before.nodes).find((n) => n.kind === 'phrase' && n.category === 'NP' && leaves(before, n.id).join() === '2');
      const vp = Object.values(before.nodes).find((n) => n.category === 'VP');
      await select(myNP.id); await drag(page.locator(`#node-${myNP.id}`), page.locator(`#node-${vp.id}`));
      const moved = await currentDoc(); assert.equal(parents(moved)[myNP.id], vp.id); assert.equal(moved.nodes[myNP.id].function, '');
      assert.equal(Object.keys(moved.nodes).length, Object.keys(before.nodes).length); record('Real drag reparents a whole subtree and clears its old function');
      await page.locator('#undo').click(); assert.deepEqual(await currentDoc(), before); record('Undo restores a reattached subtree exactly');
      await select(vp.id); const snapshot = await currentDoc();
      await drag(page.locator(`#node-${vp.id}`), page.locator(`#node-${myNP.id}`));
      assert.deepEqual(await currentDoc(), snapshot); assert((await page.locator('#instruction').innerText()).includes('inside itself')); record('Circular drag rejected without changing the tree');
      await page.locator('#check').click();
      for (const width of [390, 320, 768]) {
        await page.setViewportSize({ width, height: 900 });
        assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)); record(`No page overflow at ${width}px; tree has its own scroll area`);
        if (width === 390) await page.screenshot({ path: resolve(qa, 'mobile-worked.png'), fullPage: true });
      }
      await page.setViewportSize({ width: 1512, height: 1100 });
    }
  }
  await page.locator('[data-example="about-it"]').click();
  const answer = await currentDoc(), np = Object.values(answer.nodes).find((n) => n.category === 'NP');
  await setFunction(np.id, 'Comp'); await page.locator('#check').click();
  assert((await page.locator('#feedback').innerText()).includes('Object is the more specific complement')); record('Feedback distinguishes Comp from the figure’s more specific Obj');
  await page.locator('#feedback [data-issue="0"]').click(); assert(await page.locator('.flagged').count() > 0); record('Feedback locates the relevant connection');
  await page.locator('#undo').click(); await select(np.id); await page.locator('[data-action="ungroup"]').click();
  assert.equal(Object.values((await currentDoc()).nodes).filter((n) => n.kind === 'lexical').length, 2); record('Removing a grouping retains its words');
  await page.locator('#undo').click(); assert.deepEqual(await currentDoc(), answer);
  await page.locator('#reset-open').click(); await page.locator('#reset-cancel').click(); assert.deepEqual(await currentDoc(), answer); record('Cancelling reset retains the tree');
  await page.locator('#reset-open').click(); await page.locator('#reset-confirm').click();
  assert.equal(Object.keys((await currentDoc()).nodes).length, 2); await page.locator('#undo').click(); assert.deepEqual(await currentDoc(), answer); record('Reset affects this example and is undoable');
  await page.evaluate(() => { navigator.clipboard.writeText = async () => { throw new Error('QA clipboard denied'); }; });
  await page.locator('#copy-brackets').click(); assert(await page.locator('#copy-dialog').isVisible()); assert((await page.locator('#copy-text').inputValue()).includes('[PP')); record('Manual-copy fallback when clipboard is unavailable');
  assert.deepEqual(errors, []); record('No browser runtime errors');
  console.log(`${checks.length} browser checks passed.`);
} finally {
  await writeFile(resolve(qa, 'browser-checks.json'), JSON.stringify({ checkedAt: new Date().toISOString(), checks, runtimeErrors: errors, simulatedInput: true }, null, 2) + '\n');
  await browser.close();
}
