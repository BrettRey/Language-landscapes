import { createRequire } from 'node:module';
import { readFile, writeFile } from 'node:fs/promises';
import assert from 'node:assert/strict';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
const require = createRequire(import.meta.url);
const { chromium } = require('/Users/brettreynolds/projects/LLM-CLI-projects/tools/roughdraft-local/node_modules/@playwright/test');
const qa = dirname(fileURLToPath(import.meta.url));
const { url } = JSON.parse(await readFile(resolve(qa, 'preview.json')));
const { CONTENT: C } = await import('../dist/content.js');
const browser = await chromium.launch();
const checks = [], errors = [];
const record = (name) => checks.push(name);
const context = await browser.newContext({ viewport: { width: 1440, height: 1000 }, permissions: ['clipboard-read', 'clipboard-write'] });
const page = await context.newPage();
page.on('pageerror', error => errors.push(error.message));
const readState = () => page.evaluate(() => JSON.parse(localStorage.getItem('language-landscapes:before-workbench:v1')));
async function check(condition, label) { assert(condition, label); record(label); }
async function initial(reason = 'connection', evidence = ['complements', 'modification'], analysis = 'shared') {
  await page.locator(`#analysis-${analysis}`).check();
  for (const id of evidence) {
    await page.locator(`#attach-${id}`).check();
    await page.locator(`#claim-${id}`).selectOption(id === 'complements' ? 'options' : 'pattern');
  }
  await page.locator('#reason').selectOption(reason);
  await page.locator('#initial-text').fill('One head could have different complement options. Modification adds evidence for its category; the complementless use needs another comparison.');
  await page.getByRole('button', { name: 'Consider your reasons', exact: true }).click();
}
async function reset() {
  await page.locator('#reset-open').click();
  await page.locator('#reset-confirm').click();
}
try {
  await page.goto(url);
  await page.locator('#initial-form').waitFor();
  await check((await page.locator('#evidence-cards').innerText()).includes('Quickly is an uncontroversial adverb (Adv)'), 'Quickly baseline visible before interaction');
  await check(!(await page.locator('body').innerText()).includes('that was probably'), 'Further observation withheld initially');
  await check(await page.locator('[data-step="1"]').isDisabled(), 'Prediction stage gated on an initial record');
  await page.getByRole('button', { name: 'Consider your reasons', exact: true }).click();
  await check((await page.locator('#form-error').innerText()).includes('provisional account'), 'Missing input produces actionable feedback');
  await page.screenshot({ path: resolve(qa, 'desktop-initial-current.png'), fullPage: true });
  for (const reason of C.reasons) {
    await reset(); await initial(reason.id);
    await check((await page.locator('#feedback-title').innerText()) === C.feedback[reason.id].title, `Authored feedback: ${reason.id}`);
  }
  for (const family of C.evidence) {
    for (const claim of family.claims) {
      await page.locator(`#claim-${family.id}`).selectOption(claim.id);
      await page.getByRole('button', { name: 'Consider your reasons', exact: true }).click();
      await page.locator('.claim-discussion summary').click();
      await check((await page.locator('.claim-discussion').innerText()).includes(C.claimFeedback[`${family.id}:${claim.id}`]), `Evidence contribution feedback: ${family.id}/${claim.id}`);
    }
  }
  await reset(); await initial('connection', ['complements'], 'split');
  await check((await page.locator('.feedback').innerText()).includes(C.missingEvidence.complements), 'Single-family case prompts the missing comparison');
  await check((await page.locator('.feedback').innerText()).includes(C.conflictingReason), 'Inconsistent selected account and reason are identified');
  await page.locator('#initial-text').fill('');
  await page.getByRole('button', { name: 'Try another setting', exact: true }).click();
  await check((await page.locator('#form-error').innerText()).includes('initial explanation'), 'Initial prose must be recorded before extension');
  await reset();
  for (const expectation of C.expectations) {
    await initial('connection');
    await page.getByRole('button', { name: 'Try another setting', exact: true }).click();
    const original = (await readState()).initial;
    await page.locator(`#expectation-${expectation.id}`).check();
    await page.locator('#prediction-basis').fill('This is a QA prediction, not a learner response.');
    await page.getByRole('button', { name: 'Record expectation & reveal', exact: true }).click();
    await check((await page.locator('#prediction-feedback-title').innerText()) === C.expectationFeedback[expectation.id].title, `Prediction branch: ${expectation.id}`);
    await page.reload();
    await check((await page.locator('#prediction-feedback-title').innerText()) === C.expectationFeedback[expectation.id].title, `Prediction and reveal persist: ${expectation.id}`);
    await page.locator('[data-step="0"]').click();
    await check(await page.locator('#initial-text').count() === 0, 'Recorded initial account is preserved on returning');
    assert.deepEqual((await readState()).initial, original);
    await page.locator('[data-step="1"]').click();
    await page.getByRole('button', { name: 'Revise your case', exact: true }).click();
    await page.locator('#finalAnalysis-open').check();
    await page.locator('#final-text').fill('I am still weighing the accounts. <img src=x onerror=alert(1)> The new distribution supports a shared head, but the extent of the pattern needs further evidence.');
    await page.getByRole('button', { name: 'Compare with an annotated account', exact: true }).click();
    await check(await page.locator('.annotation').count() === 4, 'Annotated comparison opens without enforcing a preferred conclusion');
    await check(await page.locator('img').count() === 0, 'Reader prose is treated as text');
    await page.getByRole('button', { name: 'Copy my case', exact: true }).click();
    const copied = await page.evaluate(() => navigator.clipboard.readText());
    await check(copied.includes('INITIAL ACCOUNT') && copied.includes('REVISED ACCOUNT') && copied.includes('RECORDED EXPECTATION') && copied.includes(expectation.title), 'Copied case preserves the full reasoning record');
    await page.getByRole('button', { name: 'Copy case & LLM prompt', exact: true }).click();
    await page.waitForFunction(() => !document.querySelector('[data-action="copy-prompt"]').disabled);
    const copiedPrompt = await page.evaluate(() => navigator.clipboard.readText());
    await check(copiedPrompt.includes('Quickly is an uncontroversial adverb (Adv)') && copiedPrompt.includes('<reader-case>') && copiedPrompt.includes('CONTINUATION FROM THE WORKBENCH'), 'LLM handoff includes source prompt, explicit Adv baseline, and current case');
    await page.reload();
    await check((await page.locator('#final-text').inputValue()).includes('<img src=x'), 'Revised prose and comparison survive reload without interpreting markup');
    assert.deepEqual((await readState()).initial, original);
    if (expectation.id === 'open') {
      await page.locator('#final-text').fill('I favour one preposition with several complement options. This connects the three uses structurally. The modification and predicative-complement patterns give additional evidence for its category. Other words and readings need further comparison.');
      await page.locator('#finalAnalysis-shared').check();
      await page.screenshot({ path: resolve(qa, 'desktop-comparison.png'), fullPage: true });
      for (const width of [390, 320, 768]) {
        await page.setViewportSize({ width, height: 844 });
        await check(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `No horizontal overflow at ${width}px`);
        if (width === 390) await page.screenshot({ path: resolve(qa, 'mobile-comparison.png'), fullPage: true });
      }
      await page.setViewportSize({ width: 1440, height: 1000 });
      await page.evaluate(() => { document.documentElement.style.fontSize = '200%'; });
      await check(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'Layout fits at 200% text size');
      await page.screenshot({ path: resolve(qa, 'large-text.png'), fullPage: true });
      await page.evaluate(() => { document.documentElement.style.fontSize = ''; });
      await page.evaluate(() => { navigator.clipboard.writeText = async () => { throw new Error('QA denied'); }; });
      await page.getByRole('button', { name: 'Copy my case', exact: true }).click();
      await check(await page.locator('#copy-dialog').isVisible() && (await page.locator('#copy-text').inputValue()).includes('REVISED ACCOUNT'), 'Clipboard denial offers selected manual-copy text');
      await page.locator('#copy-close').click();
      await page.locator('#reset-open').click(); await page.locator('#reset-cancel').click();
      await check((await readState()).revealed, 'Cancel reset preserves the case');
    }
    await reset();
    await check(await page.locator('#initial-form').count() === 1 && await page.locator('[data-step="1"]').isDisabled(), 'Reset clears the case and closes later stages');
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await page.screenshot({ path: resolve(qa, 'mobile-initial-current.png'), fullPage: true });
  await check(errors.length === 0, 'No browser runtime errors');
} finally {
  await writeFile(resolve(qa, 'interaction-checks.json'), JSON.stringify({ checkedAt: new Date().toISOString(), checks, runtimeErrors: errors, simulatedInput: true }, null, 2) + '\n');
  await browser.close();
}
console.log(`${checks.length} interaction checks passed.`);
