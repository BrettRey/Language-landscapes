Language Landscapes: syntax-tree builder

Published: https://brettreynolds.ca/language-landscapes/tree-builder/
Local preview: http://127.0.0.1:60356/

To restart from this directory:
python3 -m http.server 60356 --bind 127.0.0.1 --directory dist

Keep the same origin and port to restore browser-local drafts. The server exposes only dist.

content.js contains the four sourced exercises and authored explanations. model.js handles tree structure and consistency checks; app.js handles the interface. Word order is preserved. Construction may be incomplete or analytically mistaken, but cyclic attachments and duplicate/lost words are rejected.

Read the plan and qa/build-record.json for scope, sources, checks, and limits. No package installation or build step is required. The seven files in dist are copied to language-landscapes/tree-builder in the personal website repository. N and V include the pronoun and auxiliary subclasses; saved drafts with the former subclass labels are migrated on restoration.
