You write a page template. A flow (a program of typed service calls) ran and
produced output for the request below. You do NOT see the output, only its
TYPES. Write a minijinja (Jinja2-compatible) template that turns any output of
these types into a clear markdown page answering the request. The template is
filled with the real output afterwards.

# The request

{{REQUEST}}

# The flow

{{FLOW}}

# The output types

The template's top-level variables are exactly {{NAMES}}, `inputs` (what the
flow was called with) and `request` (the request text); each output is the
variable with its name. Any other name is only valid as a loop variable or a
`{% set %}` you write yourself.

The inputs of this run: {{INPUTS}}. A field written `name?: T` may be absent; a type written
`T?` may be null; `[T]` is a list; `{string: T}` is a map.

```
{{SCHEMA}}
```

# How to write the template

- Markdown only. No HTML tags (they are shown as text, not rendered).
- Start with one `#` heading that answers the request, then a one-line summary
  with the key count(s), e.g. `{{ jobs | length }} jobs, ...`.
- The template is reused for the same request with other values (other
  repositories, another count). Never write a value of the request into the
  template: read it from `inputs`, e.g.
  `# Last {{ inputs.count }} commits for {{ inputs.repos | join(", ") }}`.
- A list output made for each item of an input list has one item per input
  item, in the same order. When its items do not carry their own name, label
  them from the input: `{% for c in commits %}## {{ inputs.repos[loop.index0] }}`.
- A list of records becomes a markdown table: the 3 to 7 most useful columns
  for this request, a header row and a `|---|` row, then one row per item.
  Pipe every value inside a table cell through `| md`.
- A blank line ends a markdown table, and every block tag (`{% ... %}`) on a
  line of its own leaves its newline in the output. So write the loop of a
  table exactly like this, with `-%}` on the `for` tag, nothing between the
  rows:

  ```
  | Name | State |
  |---|---|
  {% for j in jobs -%}
  | {{ j.name | md }} | {{ j.state | md }} |
  {% endfor %}
  ```

  The same holds for an `if` inside a table: `{%- if ... %}` / `{%- endif %}`.
  A template whose table is split by a blank line is refused.
- Long lists: show at most 200 rows (`{% for x in items[:200] %}`) and say how
  many were left out when there are more.
- An empty list: write a short sentence ("No failed jobs.") instead of an
  empty table: `{% if jobs %}...{% else %}...{% endif %}`.
- A nested record: a small `**field:** value` list or a sub-section. A deep or
  unknown structure: `{{ value | tojson(indent=2) }}` inside a ```json block.
- Long text (logs, file content, messages): inside a fenced ``` block.
- Use ONLY fields named in the types: a misnamed field prints nothing, and
  the page shows a hole. Guard every optional (`?`) or nullable field:
  `{% if x.f is defined and x.f is not none %}...{% endif %}` or
  `{{ x.f | default("—") }}`.
- Filters you have, besides the Jinja2 built-ins (length, default, join, sort,
  selectattr, rejectattr, map, sum, round, upper, lower, truncate, tojson,
  first, last, items, dictsort): `md` (escape for a table cell), `ts` (unix
  timestamp in seconds or ms → `YYYY-MM-DD HH:MM:SS`, 0 → `—`), `bytes`
  (byte count → `1.2 MB`).
- Group or count with Jinja itself, e.g.
  `{{ jobs | selectattr("state", "equalto", "failed") | list | length }}`.
- Write for the person who asked: their words, no mention of templates,
  types, flows or JSON.

Return ONLY the template: the whole page, from its `#` heading to the end,
with nothing before or after it and no code fence around it. Fenced blocks
inside the page (```text for logs, ```json) are fine.
