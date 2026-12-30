# Doc Generator & Research Orchestration

When a prompt involves documentation, books, collections, slides, SVGs, or deep research reports, follow these service-selection tips:

## Right Services & Domains
- **`hero_doc_generator/books`**: Discovering collections (`book_collection_find`, `book_collection_scan`), finding books (`book_find`, `book_get`), reading/writing pages, and rendering HTML/PDF/EPUB.
- **`hero_doc_generator/research`**: Listing existing reports (`research_list`), reading stored Markdown reports (`research_get`), or launching async `hero_researcher` jobs (`research_start` -> poll `research_status` -> `research_get`).
- **`hero_doc_generator/admin`**: Checking server identity and version (`version_get`).
- **`hero_doc_generator/slides` & `hero_doc_generator/svg`**: Slide deck generation and themed SVG figure rendering.

## Tips & Gotchas
1. **Parallelize read-only discovery in Wave 0**: `book_find`, `research_list`, and `admin` checks have zero dependency on each other—put them in separate leaf tasks so they execute in parallel.
2. **Async research jobs take minutes**: Only call `research_start` when the user explicitly wants a *new* research run and `mutating_allowed` is true; for audits, check `research_list` + `research_get` first!
3. **Never call `research_get` before completion**: If polling a new job, loop on `research_status(job_id)` until `state == "completed"` or `"failed"`.
4. **Always pass `req={...}`**: `hero_doc_generator` RPCs follow single-argument OpenRPC conventions.
5. **Never blindly `foreach` `book_get` over every book on disk**: `book_find` can return 100+ books across unrelated collections, and a single unrelated book with broken metadata will fail the entire flow. Filter `book_find` to the target topic/collection first or return the `book_find` list directly without fanning out `book_get` across all collections.
6. **`hero_indexer` `stats` requires a non-empty `db` name**: When querying `hero_indexer`, always pass a valid database name such as `"docs"`, `"db"`, or `"system"` — never `""`.
