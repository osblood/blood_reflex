# Presentations & Slide Decks (`hero_doc_generator`)

Use this skill whenever the user asks for a presentation, pitch deck, executive slides, or visual schematic diagrams.

## Right Services & Domains
- **`hero_doc_generator/slides`**: Managing Gen2 slide collections, creating/editing slides, rendering decks in parallel, and exporting self-contained HTML slideshows.
- **`hero_doc_generator/svg`**: Themed SVG figure creation (`draw-render-measure-review-repair` loop) and theme discovery.
- **`hero_doc_generator/books` & `hero_doc_generator/research`**: Source material when turning an existing book or research report into slides.

## Recommended Multi-Flow Pattern
1. **Wave 0 (Parallel Read-Only Discovery):**
   - Inspect available SVG/slide themes (`hero_doc_generator/svg`) and locate any source book/report (`hero_doc_generator/books` or `hero_doc_generator/research`).
2. **Wave 1 (Outline & Slide Plan — Adaptive Gate if content is open-ended):**
   - Structure 6–12 focused slides (1 clear idea per slide, title + subtitle + visual diagram or 3–4 crisp bullets, never walls of text).
3. **Wave 2 (Parallel Slide Rendering -> Export):**
   - Render slides in parallel via `hero_doc_generator/slides`, then assemble/export the HTML slideshow and return the output path.

## Tips & Gotchas
- Always check `mutating_allowed`: creating decks or writing slide files requires `allow_mutating = true`. When read-only, limit to discovering existing decks, themes, and proposing the slide outline.
- Prefer clean vector SVGs (`1920x1080` for slides) with light/dark readability over raw PNG screenshots.
