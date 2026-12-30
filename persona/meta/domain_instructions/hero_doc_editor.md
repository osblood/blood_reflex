## documents

A document is addressed by its `document_sid`, never by its file name. When
the request names a file, find the sid first: `document_search` or
`document_list`, and match on `name`. Never guess a sid.

- Rename with `document_rename`, copy with `document_copy`. Delete with
  `document_delete`; `document_restore` brings it back, `document_purge`
  removes it for good. Never purge unless the request says so.
- Every change makes a new version. `document_version_list` shows them,
  `document_version_restore` goes back to one.

## word

- Replace one section with `word_replace_section`; change a word or phrase
  everywhere with `word_replace_text`; add at the end with `word_append`.
- A table cell is set with `word_set_table_cell`. `table_index`, `row` and
  `col` count from 0, and row 0 is the header.
- Saving is part of each call. Do not look for a save step.

## excel

- Sheets are 0-indexed: the first sheet is `sheet_index` 0. To see the names
  first, call `excel_get_sheet_names`.
- A formula (a value that starts with `=`, a sum, an average) goes through
  `excel_set_formula`, never `excel_set_cell`.
- A total, sum or average row is `excel_set_formula` with e.g. `=SUM(B2:B<n>)`
  in the first empty row below the data (rows from `excel_get_used_range`);
  never compute the number yourself.
- Before writing anything placed relative to existing data, read
  `excel_get_used_range` and use its rows; never guess or count rows. Labels are
  plain text (`excel_set_cell`); formulas go through `excel_set_formula`.
- Several cells at once: `excel_set_range`. New rows at the bottom:
  `excel_append_rows`.
- Saving is part of each call. Do not look for a save step.

## powerpoint

- `slide_index` counts from 0: the user's "slide 2" is index 1.
- Change the text of one slide with `powerpoint_set_slide_text`; change a
  phrase everywhere with `powerpoint_replace_text`; add slides at the end
  with `powerpoint_append_slides`.
- Saving is part of each call. Do not look for a save step.
