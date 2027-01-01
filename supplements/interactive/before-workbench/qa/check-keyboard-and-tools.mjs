import { createRequire } from 'node:module';
import { readFile, writeFile } from 'node:fs/promises';
import assert from 'node:assert/strict';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
const require=createRequire(import.meta.url);
const {chromium}=require('/Users/brettreynolds/projects/LLM-CLI-projects/tools/roughdraft-local/node_modules/@playwright/test');
const qa=dirname(fileURLToPath(import.meta.url));
const {url}=JSON.parse(await readFile(resolve(qa,'preview.json')));
const browser=await chromium.launch();
const checks=[];
const context=await browser.newContext({viewport:{width:1440,height:1000}});
const page=await context.newPage();
async function tabsTo(id, limit=25) {
  for(let n=0;n<limit;n++) {
    if(await page.evaluate(id=>document.activeElement?.id===id,id)) return;
    await page.keyboard.press('Tab');
  }
  throw new Error(`Keyboard could not reach ${id}`);
}
try {
  await page.goto(url);
  await tabsTo('attach-complements'); await page.keyboard.press('Space');
  await tabsTo('attach-modification'); await page.keyboard.press('Space');
  await tabsTo('analysis-shared'); await page.keyboard.press('Space');
  // Native select menus in this macOS headless build ignore navigation keys,
  // including in an isolated bare-select control with no application code.
  // Configure these three native choices through Playwright's select API;
  // the remaining journey below uses actual Tab/Space/Enter events.
  await tabsTo('claim-complements'); await page.locator('#claim-complements').selectOption('options');
  await tabsTo('claim-modification'); await page.locator('#claim-modification').selectOption('pattern');
  await tabsTo('reason'); await page.locator('#reason').selectOption('open');
  await tabsTo('initial-text'); await page.keyboard.type('The observations support a comparison. I need to connect the complement patterns with the modifier evidence.');
  await page.keyboard.press('Tab'); await page.keyboard.press('Enter');
  assert.equal(await page.locator('#feedback-title').textContent(),'Turn the uncertainty into a comparison');
  checks.push('Keyboard: radios, evidence attachment, written draft and feedback; native select values configured through the select API');
  await page.keyboard.press('Tab'); await page.keyboard.press('Tab'); await page.keyboard.press('Enter');
  assert.equal(await page.locator('#prediction-form').count(),1);
  await tabsTo('expectation-fits'); await page.keyboard.press('Space');
  await tabsTo('prediction-basis'); await page.keyboard.type('I expect the further distribution to resemble PPs.');
  await page.keyboard.press('Tab'); await page.keyboard.press('Enter');
  assert.equal(await page.locator('#prediction-feedback-title').count(),1);
  await page.keyboard.press('Tab'); await page.keyboard.press('Enter');
  assert.equal(await page.locator('#final-form').count(),1);
  await tabsTo('final-text'); await page.keyboard.type('One head with several complement options connects the uses. The modification and predicative patterns supply further support. The scope of the pattern still needs checking.');
  await page.keyboard.press('Tab'); await page.keyboard.press('Enter');
  assert.equal(await page.locator('.annotation').count(),4);
  checks.push('Keyboard journey from prediction through reveal, revision and comparison completed without pointer interaction');
  await tabsTo('reset-open'); await page.keyboard.press('Enter');
  assert.equal(await page.locator('#reset-dialog').isVisible(),true);
  await page.keyboard.press('Escape');
  assert.equal(await page.locator('#reset-dialog').isVisible(),false);
  checks.push('Reset dialog supports keyboard dismissal without losing the case');
  const nativeWebMCP=await page.evaluate(()=>!!document.modelContext?.registerTool);
  const mock=await browser.newContext();
  await mock.addInitScript(()=>{
    window.__registeredTools={};
    Object.defineProperty(document,'modelContext',{value:{registerTool(tool,options){window.__registeredTools[tool.name]=tool; options?.signal?.addEventListener('abort',()=>delete window.__registeredTools[tool.name]);}}});
  });
  const toolsPage=await mock.newPage(); await toolsPage.goto(url); await toolsPage.waitForFunction(()=>Object.keys(window.__registeredTools).length===4);
  const toolResult=await toolsPage.evaluate(async()=>{
    const tools=window.__registeredTools;
    const read=()=>tools.read_before_case.execute({});
    const sameAfterFailure=async(fn)=>{const before=JSON.stringify(read());let rejected=false;try{await fn();}catch{rejected=true;}if(!rejected||JSON.stringify(read())!==before)throw new Error('Invalid input altered the case');};
    for(const tool of Object.values(tools)){if(tool.inputSchema.additionalProperties!==false)throw new Error('Missing bounded schema');}
    await sameAfterFailure(()=>tools.save_revised_before_case.execute({analysis:'shared',explanation:'Too early.'}));
    await sameAfterFailure(()=>tools.record_initial_before_case.execute({analysis:'shared',evidence:{complements:'invalid'},reason:'connection',explanation:'A case.'}));
    const initial=tools.record_initial_before_case.execute({analysis:'shared',evidence:{complements:'options',modification:'pattern'},reason:'connection',explanation:'The shared head connects the complement options. Further properties support its category.'});
    if(initial.stage!=='extend'||!initial.record.initial)throw new Error('Initial record not reflected in visible state');
    await sameAfterFailure(()=>tools.record_initial_before_case.execute({analysis:'split',evidence:{complements:'categories'},reason:'split',explanation:'Cannot overwrite the initial record.'}));
    await sameAfterFailure(()=>tools.record_before_prediction.execute({expectation:'invalid'}));
    const prediction=tools.record_before_prediction.execute({expectation:'does-not-fit',reason:'A deliberately disconfirmed test expectation.'});
    if(!prediction.record.revealed||prediction.record.prediction.expectation!=='does-not-fit')throw new Error('Prediction not preserved');
    await sameAfterFailure(()=>tools.record_before_prediction.execute({expectation:'fits'}));
    const final=tools.save_revised_before_case.execute({analysis:'open',explanation:'The further observation requires revisiting the account. The first prediction remains disconfirmed.'});
    if(final.stage!=='reconsider'||!final.record.comparisonOpen)throw new Error('Revision not reflected in visible state');
    return {names:Object.keys(tools),initialPreserved:final.record.initial.initialText===initial.record.initial.initialText,finalExplanation:final.record.finalText};
  });
  assert(toolResult.initialPreserved);
  assert.equal(await toolsPage.locator('#final-text').inputValue(),toolResult.finalExplanation);
  checks.push('Mock WebMCP contract: four tools register, valid inputs update the visible state, invalid and out-of-order inputs leave records intact');
  await mock.close();
  await writeFile(resolve(qa,'keyboard-and-tools.json'),JSON.stringify({checkedAt:new Date().toISOString(),checks,nativeWebMCP,keyboardLimitation:'Three native select menus were configured using the select API. Headless Chromium ignored keyboard selection even for an isolated bare select. Native-app and browser controls were unavailable in CUA, so full keyboard-only completion is not claimed.',webmcpValidation:'Contract tested with an injected registration mock. This browser does not supply a native ChatGPT WebMCP registry; no claim of native integration verification.'},null,2)+'\n');
  console.log(JSON.stringify({checks:checks.length,nativeWebMCP},null,2));
} finally {await browser.close();}
