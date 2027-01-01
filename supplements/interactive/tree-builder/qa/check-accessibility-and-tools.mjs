import assert from 'node:assert/strict';
import { readFile, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { EXERCISES } from '../dist/content.js';
import { check } from '../dist/model.js';
const require = createRequire(import.meta.url);
const { chromium } = require('/Users/brettreynolds/projects/LLM-CLI-projects/tools/roughdraft-local/node_modules/@playwright/test');
const qa = dirname(fileURLToPath(import.meta.url)), { url } = JSON.parse(await readFile(resolve(qa, 'preview.json')));
const KEY = 'language-landscapes:tree-builder:v1';
const browser = await chromium.launch(), checks = [], errors = [];
const record = (text) => { checks.push(text); console.log(text); };
try {
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 1100 } });
  const page = await ctx.newPage(); page.on('pageerror', (e) => errors.push(e.message));
  await page.goto(url);
  async function key(selector, value = 'Enter') {
    for (let i = 0; i < 220; i++) {
      if (await page.evaluate((s) => document.activeElement?.matches(s), selector)) { await page.keyboard.press(value); return; }
      await page.keyboard.press('Tab');
    }
    throw new Error(`Keyboard could not reach ${selector}`);
  }
  await key('#node-n0'); await key('[data-palette="lexical"][data-value="Adv"]');
  await key('#node-n1'); await key('[data-palette="lexical"][data-value="Adj"]');
  await key('#node-n0'); await key('[data-palette="phrase"][data-value="AdvP"]');
  await key('#node-n0'); await key('[data-palette="function"][data-value="Head"]');
  await key('#clear-selection'); await key('#multi-select', 'Space');
  await key('#node-n2'); await key('#node-n1'); await key('[data-palette="phrase"][data-value="AdjP"]');
  await key('#multi-select', 'Space');
  await key('#node-n2'); await key('[data-palette="function"][data-value="Mod"]');
  await key('#node-n1'); await key('[data-palette="function"][data-value="Head"]');
  await key('#check');
  assert((await page.locator('#feedback').innerText()).includes('Your connections match'));
  const saved = await page.evaluate((k) => JSON.parse(localStorage.getItem(k)), KEY);
  assert(check(saved.drafts['very-happy'].doc, EXERCISES[0]).matches);
  record('Completed very happy using only Tab, Enter, and Space; no pointer or native-select workaround');
  const height = Number(await page.locator('#canvas-resizer').getAttribute('aria-valuenow'));
  await key('#canvas-resizer', 'ArrowDown');
  assert.equal(Number(await page.locator('#canvas-resizer').getAttribute('aria-valuenow')), height + 24);
  await page.reload(); assert.equal(Number(await page.locator('#canvas-resizer').getAttribute('aria-valuenow')), height + 24);
  record('Keyboard resizing changes the workspace height and survives reload');
  await page.locator('#canvas-resizer').scrollIntoViewIfNeeded();
  const grip = await page.locator('#canvas-resizer').boundingBox();
  await page.mouse.move(grip.x + grip.width / 2, grip.y + grip.height / 2); await page.mouse.down();
  await page.mouse.move(grip.x + grip.width / 2, grip.y + grip.height / 2 + 92, { steps: 10 }); await page.mouse.up();
  assert.equal(Number(await page.locator('#canvas-resizer').getAttribute('aria-valuenow')), height + 116);
  assert.equal(Math.round(await page.locator('#tree-scroll').evaluate((e) => e.getBoundingClientRect().height)), height + 116);
  record('Pointer resize handle expands the actual canvas');
  await page.locator('#fit-height').click(); assert(Number(await page.locator('#canvas-resizer').getAttribute('aria-valuenow')) >= 422);
  record('Fit tree height exposes the complete tree vertically');
  await page.evaluate(() => { document.documentElement.style.fontSize = '200%'; });
  await page.waitForFunction(() => document.querySelector('#tree').style.width === '840px');
  assert.equal(await page.locator('.tree-node .category').first().evaluate((e) => parseFloat(getComputedStyle(e).fontSize)), 50);
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  assert(await page.locator('.tree-node').evaluateAll((items) => items.every((e) => e.scrollHeight <= e.clientHeight + 2 && e.scrollWidth <= e.clientWidth + 2)));
  record('At 200% text size, labels and tree geometry enlarge together without clipping or page overflow');
  await page.screenshot({ path: resolve(qa, 'large-text.png'), fullPage: true });

  const toolsContext = await browser.newContext({ viewport: { width: 1440, height: 1100 } });
  await toolsContext.addInitScript(() => {
    window.qaTools = {};
    Object.defineProperty(document, 'modelContext', { value: { registerTool(tool) { window.qaTools[tool.name] = tool; } } });
  });
  const tp = await toolsContext.newPage(); tp.on('pageerror', (e) => errors.push(e.message)); await tp.goto(url);
  const names = await tp.evaluate(() => Object.keys(window.qaTools));
  assert.deepEqual(names, ['read_syntax_workspace', 'save_syntax_tree', 'check_syntax_tree', 'show_worked_syntax_tree']);
  const call = (name, input = {}) => tp.evaluate(({ name, input }) => window.qaTools[name].execute(input), { name, input });
  assert.equal((await call('read_syntax_workspace')).workedTree, undefined);
  for (const ex of EXERCISES) {
    await call('save_syntax_tree', { example: ex.id, trees: [ex.answer] });
    assert((await call('check_syntax_tree')).matches);
  }
  const before = await call('read_syntax_workspace');
  for (const input of [
    { example: 'unknown', trees: [] },
    { example: 'very-happy', trees: [{ ...EXERCISES[0].answer, function: 'Subj' }] },
    { example: 'very-happy', trees: [{ kind: 'lexical', category: 'V', function: '', word: 0 }] },
    { example: 'very-happy', trees: [], unwanted: true }
  ]) {
    await assert.rejects(call('save_syntax_tree', input)); assert.deepEqual(await call('read_syntax_workspace'), before);
  }
  for (const name of ['read_syntax_workspace', 'check_syntax_tree', 'show_worked_syntax_tree']) {
    await assert.rejects(call(name, { unwanted: true })); assert.deepEqual(await call('read_syntax_workspace'), before);
  }
  assert((await call('show_worked_syntax_tree')).workedTreeVisible); assert(await tp.locator('#worked').isVisible());
  record('Four optional tools pass mock registration, valid transitions, and atomic invalid-input checks (native registry not available)');

  const wrongWord = structuredClone(EXERCISES[0].answer);
  wrongWord.children[0].children[0].function = 'Subj';
  await call('save_syntax_tree', { example: 'very-happy', trees: [wrongWord] }); await call('check_syntax_tree');
  const feedback = await tp.locator('#feedback').innerText();
  assert(feedback.includes('These labels are inconsistent') && feedback.includes('A word heads its phrase') && !feedback.includes('in the book') && !feedback.includes('lexeme'));
  await tp.locator('#feedback [data-issue="0"]').click(); assert.equal(await tp.locator('.flagged').count(), 2);
  await tp.screenshot({ path: resolve(qa, 'word-function-feedback.png'), fullPage: true });
  record('Word labelled Subj gets a direct head/phrase explanation; both nodes can be located');
  const wrongHead = structuredClone(EXERCISES[0].answer); wrongHead.children[1].category = 'V';
  await call('save_syntax_tree', { example: 'very-happy', trees: [wrongHead] }); await call('check_syntax_tree');
  assert((await tp.locator('#feedback').innerText()).includes('labelled “happy” V but made it the head of an AdjP'));
  assert(!(await tp.locator('#feedback').innerText()).includes('in the book'));
  await tp.screenshot({ path: resolve(qa, 'head-category-feedback.png'), fullPage: true });
  record('V heading AdjP gets an internal-consistency explanation before source comparison');
  const wrongPhrase = structuredClone(EXERCISES[0].answer); wrongPhrase.children[0].function = 'Subj';
  await call('save_syntax_tree', { example: 'very-happy', trees: [wrongPhrase] }); await call('check_syntax_tree');
  assert((await tp.locator('#feedback').innerText()).includes('Very modifies happy'));
  record('Phrase-function feedback explains the actual modifying relationship');

  const touchContext = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  const mobile = await touchContext.newPage(); mobile.on('pageerror', (e) => errors.push(e.message)); await mobile.goto(url);
  assert.equal(await mobile.locator('#toolbox').evaluate((e) => e.open), false);
  await mobile.locator('[data-example="about-it"]').tap();
  await mobile.locator('#node-n0').tap(); await mobile.locator('#toolbox summary').tap(); await mobile.locator('[data-palette="lexical"][data-value="P"]').tap();
  await mobile.locator('#node-n1').tap(); await mobile.locator('[data-palette="lexical"][data-value="N"]').tap();
  await mobile.locator('[data-palette="phrase"][data-value="NP"]').tap();
  await mobile.locator('#node-n1').tap(); await mobile.locator('[data-palette="function"][data-value="Head"]').tap();
  await mobile.locator('#clear-selection').tap(); await mobile.locator('#multi-select').tap();
  await mobile.locator('#node-n0').tap(); await mobile.locator('#node-n2').tap(); await mobile.locator('[data-palette="phrase"][data-value="PP"]').tap();
  await mobile.locator('#multi-select').tap();
  await mobile.locator('#node-n0').tap(); await mobile.locator('[data-palette="function"][data-value="Head"]').tap();
  await mobile.locator('#node-n2').tap(); await mobile.locator('[data-palette="function"][data-value="Obj"]').tap();
  await mobile.locator('#check').tap(); assert((await mobile.locator('#feedback').innerText()).includes('Your connections match'));
  record('Completed about it with touch taps, including grouping and functions');
  await mobile.locator('#toolbox summary').tap(); await mobile.locator('#fit-height').tap();
  assert(await mobile.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  await mobile.screenshot({ path: resolve(qa, 'mobile-tap-complete.png'), fullPage: true });
  assert.deepEqual(errors, []); record('No runtime errors in keyboard, touch, resize, or tool scenarios');
} finally {
  await writeFile(resolve(qa, 'accessibility-and-tools.json'), JSON.stringify({ checkedAt: new Date().toISOString(), checks, runtimeErrors: errors, nativeWebMCPVerified: false, toolValidation: 'Injected registry contract check only', simulatedInput: true }, null, 2) + '\n');
  await browser.close();
}
