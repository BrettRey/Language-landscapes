#!/usr/bin/env python3
"""Export static JSON data for the GitHub Pages companion.

Reuses the parsing and structure-building code in run_ai_companion_chat.py
(ChatApp) and writes retrieval-ready JSON into the personal-website repo:

  data/toc.json             book metadata, chapter summaries, landing source
  data/chapters/<id>.json   one read-view payload per chapter
  data/glossary.json        glossary entries with related-chapter hints
  data/index.json           subject-index entries with cross-references
  data/chunks.json          slim chunk records for client-side retrieval

No third-party dependencies. Run from anywhere:

  python3 scripts/export_static_companion.py
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from run_ai_companion_chat import (  # noqa: E402
    DEFAULT_CHUNKS,
    DEFAULT_INDEX_CROSSREFS,
    DEFAULT_INDEX_OUTLINE,
    DEFAULT_MANIFEST,
    DEFAULT_SYSTEM_PROMPT,
    DEFAULT_TOC,
    ROOT,
    WEB_DIR,
    ChatApp,
)

DEFAULT_OUTPUT = (
    ROOT.parent.parent.parent
    / "personal"
    / "personal-website"
    / "language-landscapes"
    / "companion"
    / "data"
)

# Keys in the server config payload that only make sense for the local server.
SERVER_ONLY_CONFIG_KEYS = {"chunks_path", "default_model", "openai_available"}


def write_json(path: Path, payload: object) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    path.write_text(text, encoding="utf-8")
    return len(text.encode("utf-8"))


def slim_chunks(app: ChatApp) -> list[dict[str, object]]:
    """Keep only the fields retrieval and citation need.

    chapter_id and passage_id are included so the client can link a retrieved
    chunk back to its passage in Read view without loading every chapter.
    """
    rows: list[dict[str, object]] = []
    for chunk in app.chunks:
        passage_id = app.passage_id_by_chunk_id.get(chunk.chunk_id)
        chapter_id = None
        if passage_id:
            chapter_id = app.passage_by_id[passage_id]["chapter_id"]
        row: dict[str, object] = {
            "chunk_id": chunk.chunk_id,
            "anchor": chunk.anchor,
            "chapter_id": chapter_id,
            "passage_id": passage_id,
            "chapter_title": chunk.chapter_title,
            "section_title": chunk.section_title,
            "text": chunk.text,
        }
        # The server's title boost also counts subsection, subsubsection, and
        # box titles; include them (only when present) so the JS scorer
        # reproduces the Python scores exactly.
        if chunk.subsection_title:
            row["subsection_title"] = chunk.subsection_title
        if chunk.subsubsection_title:
            row["subsubsection_title"] = chunk.subsubsection_title
        if chunk.box_title:
            row["box_title"] = chunk.box_title
        rows.append(row)
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Data output directory.")
    args = parser.parse_args()

    app = ChatApp(
        chunks_path=DEFAULT_CHUNKS,
        manifest_path=DEFAULT_MANIFEST,
        toc_path=DEFAULT_TOC,
        system_prompt_path=DEFAULT_SYSTEM_PROMPT,
        index_outline_path=DEFAULT_INDEX_OUTLINE,
        index_crossrefs_path=DEFAULT_INDEX_CROSSREFS,
        default_model="unused",
        web_dir=WEB_DIR,
    )

    output: Path = args.output
    sizes: dict[str, int] = {}

    config = {key: value for key, value in app.config().items() if key not in SERVER_ONLY_CONFIG_KEYS}
    sizes["toc.json"] = write_json(output / "toc.json", config)

    chapters_total = 0
    for chapter_id in app.chapter_order:
        payload = app.chapter_payload(chapter_id)
        chapters_total += write_json(output / "chapters" / f"{chapter_id}.json", payload)
    sizes[f"chapters/*.json ({len(app.chapter_order)} files)"] = chapters_total

    sizes["glossary.json"] = write_json(output / "glossary.json", {"entries": app.glossary_entries})
    sizes["index.json"] = write_json(output / "index.json", {"entries": app.index_entries})
    sizes["chunks.json"] = write_json(output / "chunks.json", slim_chunks(app))

    total = sum(sizes.values())
    print(f"Wrote static companion data to {output}")
    for name, size in sizes.items():
        print(f"  {name}: {size / 1024:.1f} KB")
    print(f"  total: {total / 1024:.1f} KB ({total / (1024 * 1024):.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
