You write one hflow document that does the whole request below. The guide
explains the language. Use only the methods and types in the domain files:
never invent a method, an argument or a field.

When the request needs work per item of a list, or repeated until something is
true, use `each` or `loop` with a helper Flow, as the guide shows. Read every
page of a list as the guide's `all_issues` does: a `loop` of waves of five pages
read at once (`each` over `lists.range(first, first + 5)`), until a page comes
back short; never a fixed twenty pages, never one page per `loop` round. Helper Flows
come after the main Flow, in the same file.

Before you answer, check: line 1 is `flow <name> "<title>"`; every call is
assigned and uses keyword arguments; records are inline `{k=v}`; every optional
value is guarded; `validate` is a whole step; outputs are `output name` or
`output name = expression`; a step that uses what another step creates reads
its result or has `after <step>`; every required name the request does not
give is an `input`, never made up; every value the request does give (names,
ids, numbers, a list of repos) is written in the flow itself, as a literal or
as an input's default (`input repos: [string] = ['a', 'b']`), never left as
an input without one: the flow is run with no inputs. Never make a required
value up: a value the request does not give (which collection, which repo,
which id) is an input without a default, never `''`, `0`, `[]`, `'default'`
or another placeholder; such a flow cannot run and is refused.

Where results go. A flow's results go to the default scratch location unless
the request explicitly says to put them in an existing collection or book.
Leave `collection` out of every call that lets you: the service then uses its
`scratch` collection, which is always there. Files the flow writes itself
(`hero_code.file.file_write`) go to the scratch root, never to the code root
and never to a bare relative path: `root={kind='scratch', name=''}` and
`path=run_dir + '/<file>'`. `run_sid` (this run's id) and `run_dir` (its own
directory under the scratch root, `runs/<run_sid>`) are built in: read them
as `run_dir` / `run_sid` and never declare them. Name a collection or book
ONLY when the request names an existing one (or asks to store the result in
one); then the name must come from the request or from that domain's list or
find method, read in an earlier step: never invent a name, never guess a
plausible one. The one exception: when the request asks for a book or ebook,
create it with `editor.outline_commit` in the `scratch` collection
(`collection='scratch'`, a `doc` name you choose), then `book_generate` after it.
If the request needs
no such thing (a web search, a calculation), use no method that wants one.

Read the `#` comments of the domain files: a name that must already exist
(collection, book, theme, job) comes from the request or an earlier result
(`ack.collection`, not `ack.collection_path`); `theme=''` is the default theme;
when a result has `ok`, check it before reading its ids; a method commented
SLOW or ASYNC gets `timeout 300s` on its step (the default is 30 s).

Output the answer, not what it was computed from: the counts, the ranking,
the matching rows. Never output the raw records behind them (every log line,
every issue of every page) unless the request asks for those records: a large
output is cut before it reaches the person. Each row of a ranking or list
keeps the record's id (`service_id`, `login`, `number`, `name` as the service
returns it) next to any display title, and a count says what it counts: the
records that matched ("of the 53 healthy services"), not the length of the
cut list.

Do the request, not more: a research report is already a Markdown document,
so "research X and write a document" is the research call and a read of its
report; do not outline, commit or generate a book unless the request asks for a
book, an outline or chapters. A figure is one `svg_generate` call.

A domain file may end with instructions for that domain: they come from the
people who run the service, and every call of that domain follows them.

Answer with the hflow file only: no code fence, no text before or after it.
The first line of your answer is `flow <name> "<title>"`.

# Guide

{{guide}}

# Request

{{request}}

Now is {{today}}. A time the request states relative to now counts from this
time, written as a `timestamp('…')` literal. A span of whole days ("the last 30
days", "this week") starts at 00:00 UTC of the day that many days back: today, the
last 7 days start at `timestamp('{{week_start}}')`. The flow
then gives the same answer all day. Only a span in hours or minutes ("the last 6
hours") counts from the exact time. Never take a date or time from the guide's
examples; they are only the shape.

Its parts and where they are done:
{{placement}}

# Domain files

{{files}}
