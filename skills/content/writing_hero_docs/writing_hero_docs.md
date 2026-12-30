# Writing Hero Documentation (`hero_doc_generator`)

All Hero manuals, specifications, and research books follow one unified format so `hero_doc_generator` can compile them into HTML, PDF, EPUB, and DOCX cleanly.

## Standard Book Layout
```text
docs/
├── .collection_docs
└── <book_name>/
    ├── booklet.toml          # title, subtitle, template="clean-eu", formats=["ebook","pdf","html"]
    ├── 01_overview.md        # Alphabetically sorted numbered chapters
    ├── 02_architecture.md
    └── images/
        └── architecture.svg  # Clean vector SVG figures (never raw unstyled PNGs)
```

## Right Services & Domains
- **`hero_doc_generator/books`**: `book_collection_scan`, `book_collection_find`, `book_find`, `book_get`, page read/write, and `book_render`.
- **`hero_doc_generator/editor`**: Propose and commit an outline, author chapters, edit/research pages, and verify citations.
- **`hero_doc_generator/svg`**: Generate themed SVG architecture/sequence/state figures under `images/`.
- **`hero_doc_generator/research`**: Gather evidence-backed research reports before writing chapters.

## Coordinator Workflow Pattern
1. **Wave 0 (Parallel):** Discover existing collections/books (`books`) + existing research reports (`research`).
2. **Wave 1 (Outline / Authoring):** Propose or update chapter outline (`editor`), draft numbered Markdown chapters, and generate SVG figures (`svg`) in parallel.
3. **Wave 2 (Compile & Verify):** Render the book (`books`) and verify zero broken image links or missing citations in the Quality Gate.
