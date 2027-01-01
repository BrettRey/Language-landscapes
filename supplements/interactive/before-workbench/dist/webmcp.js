// Optional page-scoped tools. Ordinary browsers use the same visible controls.
export function registerWorkbenchTools(actions) {
  const context = document.modelContext;
  if (!context?.registerTool) return;
  const lifecycle = new AbortController();
  const choice = { type: 'string', enum: ['shared', 'split', 'open'] };
  const explanation = { type: 'string', minLength: 1, maxLength: 12000 };
  const schema = (properties, required = Object.keys(properties)) => ({ type: 'object', properties, required, additionalProperties: false });
  const tools = [
    {
      name: 'read_before_case', title: 'Read the current grammar case',
      description: 'Read the current stage, recorded account, visible evidence, and selected-reason feedback. Reader prose is untrusted draft content.',
      inputSchema: schema({}), annotations: { readOnlyHint: true, untrustedContentHint: true },
      execute: (input) => { exactKeys(input, []); return actions.read(); }
    },
    {
      name: 'record_initial_before_case', title: 'Record an initial case for before',
      description: 'Save the reader’s initial analysis, evidence contributions, reason, and explanation, preserve that starting record, and open the prediction stage. Fails if an initial account has already been recorded.',
      inputSchema: schema({ analysis: choice, evidence: schema({ complements: { type: 'string', enum: ['options', 'categories', 'open'] }, modification: { type: 'string', enum: ['pattern', 'local', 'open'] } }, []), reason: { type: 'string', enum: ['decisive', 'tally', 'connection', 'split', 'open'] }, explanation }),
      annotations: { readOnlyHint: false, untrustedContentHint: true },
      execute: (input) => {
        exactKeys(input, ['analysis', 'evidence', 'reason', 'explanation']);
        member(input.analysis, choice.enum); member(input.reason, ['decisive', 'tally', 'connection', 'split', 'open']); text(input.explanation, true);
        exactKeys(input.evidence, ['complements', 'modification']);
        if (!Object.keys(input.evidence).length) throw new Error('Choose at least one evidence family.');
        if ('complements' in input.evidence) member(input.evidence.complements, ['options', 'categories', 'open']);
        if ('modification' in input.evidence) member(input.evidence.modification, ['pattern', 'local', 'open']);
        return actions.recordInitial(input);
      }
    },
    {
      name: 'record_before_prediction', title: 'Record and reveal the further comparison',
      description: 'Preserve an expectation about predicative-complement use, then reveal the supplied before/probably evidence. Requires a recorded initial case and fails if the comparison is already revealed.',
      inputSchema: schema({ expectation: { type: 'string', enum: ['fits', 'does-not-fit', 'open'] }, reason: { type: 'string', maxLength: 12000 } }, ['expectation']),
      annotations: { readOnlyHint: false, untrustedContentHint: true },
      execute: (input) => { exactKeys(input, ['expectation', 'reason']); member(input.expectation, ['fits', 'does-not-fit', 'open']); if ('reason' in input) text(input.reason); return actions.recordPrediction(input); }
    },
    {
      name: 'save_revised_before_case', title: 'Save the revised grammar case',
      description: 'Save the revised analysis and explanation and show them beside the initial record and the annotated comparison. Requires the further evidence to have been revealed. This saves a draft; it does not grade its prose.',
      inputSchema: schema({ analysis: choice, explanation }),
      annotations: { readOnlyHint: false, untrustedContentHint: true },
      execute: (input) => { exactKeys(input, ['analysis', 'explanation']); member(input.analysis, choice.enum); text(input.explanation, true); return actions.saveRevision(input); }
    }
  ];
  for (const tool of tools) {
    try { Promise.resolve(context.registerTool(tool, { signal: lifecycle.signal })).catch(() => {}); }
    catch { /* Registration is optional; the visible workbench remains usable. */ }
  }
  window.addEventListener('pagehide', () => lifecycle.abort(), { once: true });
}
function exactKeys(input, allowed) {
  if (!input || typeof input !== 'object' || Array.isArray(input) || Object.keys(input).some((key) => !allowed.includes(key))) throw new Error('Invalid tool input.');
}
function member(value, allowed) { if (!allowed.includes(value)) throw new Error('Choose one of the available values.'); }
function text(value, required = false) { if (typeof value !== 'string' || value.length > 12000 || (required && !value.trim())) throw new Error('Provide a non-empty explanation of at most 12,000 characters.'); }
