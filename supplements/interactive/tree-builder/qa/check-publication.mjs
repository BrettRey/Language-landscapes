import assert from 'node:assert/strict';
import { writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { EXERCISES } from '../dist/content.js';
import { fromTree, clone } from '../dist/model.js';
const require = createRequire(import.meta.url);
const { chromium } = require('/Users/brettreynolds/projects/LLM-CLI-projects/tools/roughdraft-local/node_modules/@playwright/test');
const url = process.argv[2] || 'http://127.0.0.1:60356/';
const KEY = 'language-landscapes:tree-builder:v1', checks = [], errors = [];
const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1100 } });
  page.on('pageerror', (e) => errors.push(e.message));
  assert.equal((await page.goto(url)).status(), 200);
  await page.waitForSelector('#lexical-palette button');
  assert.deepEqual(await page.locator('#lexical-palette button').evaluateAll((els) => els.map((e) => e.dataset.value)), ['N', 'V', 'Adj', 'Adv', 'P', 'D']);
  checks.push('Six word categories, with N and V and no subclass palette entries');
  const ex = EXERCISES[3], legacy = fromTree(ex.answer, ex);
  for (const n of Object.values(legacy.nodes)) if (n.kind === 'lexical') n.category = n.category === 'N' ? 'Npro' : n.category === 'V' ? 'Vaux' : n.category;
  const previous = clone(legacy);
  Object.values(previous.nodes).find((n) => n.kind === 'lexical' && n.word === 1).category = 'Adj';
  await page.evaluate(({ KEY, ex, legacy, previous }) => localStorage.setItem(KEY, JSON.stringify({ version: 1, current: ex.id, canvasHeight: 730, drafts: { [ex.id]: { doc: legacy, undo: [previous], redo: [legacy], hints: 1, worked: true } } })), { KEY, ex, legacy, previous });
  await page.reload();
  await page.locator('#show-worked').click();
  await page.locator('#check').click();
  assert.match(await page.locator('#feedback').innerText(), /Your connections match/);
  const saved = await page.evaluate((key) => JSON.parse(localStorage.getItem(key)), KEY);
  assert(!/Npro|Vaux/.test(JSON.stringify(saved)));
  assert.equal(saved.drafts[ex.id].undo.length, 1);
  assert.equal(saved.drafts[ex.id].redo.length, 1);
  assert.equal(saved.canvasHeight, 730);
  assert.equal(await page.locator('#answer tspan').count(), 0);
  checks.push('Legacy saved tree, undo, redo, hints, worked answer, and canvas height survive migration');
  await page.locator('#undo').click(); await page.locator('#check').click();
  assert.match(await page.locator('#feedback').innerText(), /inconsistent/);
  await page.locator('#redo').click(); await page.locator('#check').click();
  assert.match(await page.locator('#feedback').innerText(), /Your connections match/);
  checks.push('Migrated undo and redo restore the corresponding analyses');
  for (const item of EXERCISES) {
    await page.locator(`[data-example="${item.id}"]`).click();
    await page.locator('#show-worked').click();
    assert.equal(await page.locator('#answer svg').count(), 1);
    assert(!/Npro|Vaux|PRO|AUX/.test(await page.locator('#answer').innerText()));
  }
  checks.push('All four worked trees render with simplified labels');
  assert.equal(await page.locator('.masthead a').getAttribute('href'), 'https://brettreynolds.ca/language-landscapes/');
  await page.setViewportSize({ width: 390, height: 844 });
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  checks.push('Book navigation and mobile page width verified');
  if (url.startsWith('https://')) {
    await page.goto('https://brettreynolds.ca/language-landscapes/');
    await page.locator('a[href="tree-builder/"]').click();
    await page.waitForSelector('#lexical-palette button', { state: 'attached' });
    await page.locator('#toolbox summary').click();
    await page.waitForSelector('#lexical-palette button');
    assert.equal(new URL(page.url()).pathname, '/language-landscapes/tree-builder/');
    checks.push('Live book hub opens the published builder');
  }
  assert.deepEqual(errors, []);
  await writeFile(new URL(url.startsWith('https://') ? './publication-browser-live.json' : './publication-browser-local.json', import.meta.url), JSON.stringify({ checkedAt: new Date().toISOString(), url, checks, errors }, null, 2) + '\n');
  console.log(`${checks.length} publication checks passed at ${url}`);
} finally { await browser.close(); }
