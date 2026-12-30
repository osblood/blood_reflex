# hflow in short

## How it works

An hflow document is a small program: a **Flow** of named steps. A step calls one
method of a Hero service, or computes a value from earlier steps. hero_reflex
reads the document, **checks** it against the real method signatures (every
method, argument, field and type must exist and fit), and only then runs it.
Steps run as soon as the steps they read are done. A document either checks
or is refused with errors; nothing is guessed.

You get the methods as `interface.hflow` files, one per domain:

```text
svc.domain.method(arg: Type, opt?: Type, n: int = 5) -> Result   # what it does
Record = {field: string, other?: [Item]}                         # a record type
Choice = 'a' | 'b'                                               # an enum
```

`arg` is required, `opt?` optional, `n` has a default. `[T]` is a list, `T?`
may be null. Use only methods, arguments and fields from these files.

## A document

```hflow
flow failed_jobs "Failed jobs and how many there are"

jobs = hero_proc.jobs.job_list_full()
failed = jobs.filter(j, j.status == 'failed')

output failed
output count = size(failed)
```

- Line 1 is `flow <name> "<title>"`, name `[a-z][a-z0-9_]*`.
- **Call step**: `name = svc.domain.method(arg=value)`. Always the full
  three-part name, keyword arguments only, every call assigned to a name.
- **Transform step**: `name = <CEL expression>` over earlier steps.
  It only reshapes; it never invents data.
- **Output**: `output step` or `output name = <expression>`.
- **Input**: `input name: type` only for what the request leaves open; use it
  by its bare name. What the request states is a literal: `'nginx'`, `20`.
  A required name the request does not give (a collection, a doc, a host) is
  an input too: never make one up.
  Two inputs are built in and are never declared: `run_sid` (this run's id)
  and `run_dir` (its own scratch directory, `runs/<run_sid>`, relative to the
  scratch root; the executor creates it and removes it after 7 days).

## Order

Steps that read nothing from each other run **at the same time**. When a step
needs what another step creates or changes (a doc, a collection, a job), it
must come after it: read the earlier step's result in its arguments, or add
the modifier `after <step>` on an indented line when it reads nothing.

```hflow
book = svc.editor.outline_commit(req={collection=collection, doc='geneva', title=t, chapters=cs})
run = svc.editor.book_generate(req={collection=collection, doc='geneva'})
    after book
```

Do one way of doing the request, not two.

## Values

- Text `'...'`, numbers, `true`/`false`, lists `[1, 2]`.
- Records are `{field=value}`, written **inline in the call**.
- A method with one record parameter (`req: X`, `input: X`) takes that record:
  `hero_proc.jobs.job_logs(req={sid=sid, lines=20})`.
- Expressions are CEL: `and or not`, `a == b`, `c ? x : y`, `xs.filter(x, ...)`,
  `xs.map(x, ...)`, `xs.exists(x, ...)`, `size`, `contains`, `string`, `int`,
  `'%s: %d'.format([a, n])`.
- Order and cut a list with these, nothing else (no `xs[0:10]` slices, no
  arguments to `sort`): records `xs.sortBy(x, x.size)` (ascending, by an int,
  double or text key), plain values `xs.sort()`, then `.reverse()` for
  largest first and `.slice(0, 10)` for (at most) the first ten; a shorter
  list gives all it has. The ten largest files:
  `top = files.sortBy(f, f.size).reverse().slice(0, 10)`. The largest one:
  `size(xs) > 0 ? xs.sortBy(x, x.bytes).reverse()[0] : <default>`.
- A list method with `limit` / `page` returns **one page**, and its default
  page is small. To count or read "all" of something, set `limit` to its
  largest allowed value and read the pages in waves of five at once until
  a page comes back shorter than `limit` (the flow `all_issues` in the section
  Loops): the list is complete when any page came back shorter than `limit`. A
  count is the size of all pages together, never of one page. Never read one
  page per `loop` round: a page of a long list can take ten seconds. A flow
  found below that pages that way is to be rewritten this way.
- A row with some fields changed is `row.merge({done=true, note=n})`: the
  same type, the other fields kept. Never write the whole record out again.
- Count per key (per label, per author, per service) with
  `xs.countBy(x, x.author)`: one pass, `[{key, n}]` with the largest `n`
  first, so `xs.countBy(x, x.author).slice(0, 5)` is the top five. A row has
  only `key` and `n`: rename with `.map(r, {author=r.key, issues=r.n})`. To
  count a list of names against another list (members against issue
  authors), count once, then look each name up in the counts:
  `counts = issues.countBy(i, i.author)` then
  `members.map(m, cel.bind(hit, counts.filter(c, c.key == m), {login=m, n=size(hit) > 0 ? hit[0].n : 0}))`.
  Never `keys.map(k, size(xs.filter(x, x.key == k)))` over a long list: it
  reads the whole list once per key and stops at the cost limit.
- Top N keeps the ties at the cut: when the request or the expected outcome
  says ties count ("ties are shown"), or the Nth and the next have the same
  count, return everyone tied with the Nth, not an arbitrary N:
  `top = counts.filter(c, size(counts.filter(o, o.n > c.n)) < 5)` (fewer than
  five rank above it; no index, so it also works with `count` as an input).
- "On how many different X": de-duplicate per X before counting. Two comments
  by one person on one issue count once: take each issue's distinct
  commenters (`logins.distinct()`) in its helper, then count the rows across
  issues (`rows.countBy(r, r.login)`). Counting comment rows counts comments.
- Narrow first, then compute. When the request is about some of the items
  (one person's issues, the open ones, one repository), filter to them once
  (`mine = issues.filter(i, i.user.login == 'mik-tf')`) and take every count,
  ranking and "most ..." from `mine`, never from the full list.
- Read a long list once. For open and closed (or any split by a field), read
  `state='all'` once and split it with `filter` on the item's `state`; two
  paged reads of the same list cost twice the time, and a page of a long list
  can take ten seconds.
- A repository written `owner/name` is two arguments, never one: a method
  with `owner` and `repo` takes `owner='lhumina_code', repo='hero_agent'`.
  For a list of `owner/name` texts, split each in the helper:
  `parts = full.split('/')`, then `size(parts) > 1 ? parts[1] : full`.
- Ask a list for no more than the answer needs: a method with `brief`
  (`issue_list`) leaves out the long text of each item; set `brief=true` to
  count, rank or list titles, and leave it out only when the answer quotes
  the text.
- Use what a list already returns. A list item often carries a count or a
  summary (an issue's `comments`, a repository's `open_issues_count`, a
  service's `state`): read that field. Call a method per item only for
  something the list does not have, never to count what a field already
  counts — even when the request says to count by reading each item's list
  ("count each issue's comments with the comment list"): the field is that
  same count, from the read the flow already made.
- Text: `s.lowerAscii()`, `s.upperAscii()`, `s.contains('x')`,
  `s.matches('regex')`, `s.split('/')`. There is no `lower()` or `upper()`.
- The level of a log line is `l.logLevel()`: `'warn'`, `'error'`, `'info'`,
  `'debug'`, `'trace'` or `''`. It reads the level field in any case and
  format (`[WARN] x`, a timestamp then `WARN`, colour codes, `ERR`,
  `level=warning`) and never the message, so an INFO line saying "protocol
  error" is `'info'`. Count WARN and ERROR lines with
  `lines.filter(l, l.logLevel() in ['warn', 'error'])`. Never match the words
  with `contains`, `matches` or `split`. When a method returns log entries
  with a `level` field, filter on that field.
- An empty list has no element type on its own: `x = []` as a step is refused.
  Pass `[]` straight to a helper input that has a type (`issues=[]` below),
  or write a typed empty list as `xs.filter(x, false)`.
- Times: a time the request gives is `timestamp('2026-11-04T11:15:00+01:00')`,
  a span `duration('168h')`; unix seconds are `int(timestamp('…'))`. Never
  work a unix number out yourself. For a `u32` argument it is a step:
  `start = validate int(timestamp('…')) as u32`. There is no `now()`.
  "The last 30 days" with today given is a window from today minus the span;
  an output that names it (`since`) holds that start, not today's date.

## Optional values

The checker proves a value exists before it is used.

| Value | Guard |
|---|---|
| optional field `x.f` (scalar) | `has(x.f) ? x.f : ''` (default of the field's type) |
| optional list or record | a step: `items = validate res.items as [svc/domain/Item]` |
| optional string passed to a required argument | a step: `sid = validate job.sid as string` |
| first element | `size(xs) > 0 ? xs[0] : <default>` |
| first record that matches | `hits = xs.filter(x, x.text == 'Price')` then `first = size(hits) > 0 ? hits[0] : <default>`, or guard the next step on `size(hits) > 0` |
| optional field inside `map` | `xs.map(x, has(x.f) ? x.f : '')` or `xs.map(x, x.?f.orValue(''))` |

A step id binds once: give a validated value a new name, never reuse the id.

`validate` is always a whole step, never inside an expression. The checker
sometimes suggests "filter first, `xs.filter(x, has(x.f)).map(x, x.f)`": that
form is still refused; guard inside the `map` as above.

## Loops

Pick the form the request needs:

1. **Reshape a list, no call per item**: CEL, no loop: `xs.filter(...)`, `xs.map(...)`.
2. **A call for every item**: `each` + a helper Flow.
3. **Repeat until something is true** (wait, poll): `loop` + a helper Flow.

A helper Flow goes in the **same file, after the main Flow**, with its own
`flow` line, its inputs and outputs. An input of a service type names it in
full: `input job: hero_proc/jobs/Job`.

```hflow
flow failed_logs "Last 20 log lines of every failed job"

jobs = hero_proc.jobs.job_list_full()
failed = jobs.filter(j, j.status == 'failed')
tails = each failed -> job_tail(job=item)
    parallel 4
output logs = tails.map(t, t.lines)

flow job_tail "Last 20 log lines of one job"
input job: hero_proc/jobs/Job
sid = validate job.sid as string
lines = hero_proc.jobs.job_logs(req={sid=sid, lines=20})
output lines
```

`item` is the current element. The result is a list of the helper's outputs
(`t.lines`), and one failed item fails the step. To keep going past failures
add `mode collect`: each result is then `{ok, value?, error?}`: `value` holds
the helper's outputs and `error` is `{class, code, message}`. Read them as
`tails.map(t, t.?value.?lines.orValue([]))` and
`tails.filter(t, not t.ok).map(t, t.?error.?message.orValue(''))`. Never name
a helper output `value` (it would be `t.?value.?value`).

**Read every page** of a list in waves of five pages, until one wave holds a
short page. A page of a long list can take ten seconds; the five pages of a
wave are read together, so a wave takes one page's time, and most lists end in
the first wave. Do not read a fixed twenty pages: nearly all of them would be
empty calls. The list is complete when some page came back shorter than
`limit`; report that as `complete` (a list still going after the last wave is
reported `complete = false`, never as everything). The loop's state is the
helper's inputs: `issues` is carried from wave to wave, `first` moves on by
five, and `short` stays true once a short page was seen.

```hflow
flow all_issues "Every issue of one repository, five pages at a time until a short page"
input owner: string
input repo: string

all = loop issue_wave(owner=owner, repo=repo, first=1, issues=[], short=false) until item.short
    max 8
output issues = all.issues
output count = size(all.issues)
output complete = all.short

flow issue_wave "Five pages from page first, read at once"
input owner: string
input repo: string
input first: int
input issues: [hero_forge_api_server/issue/Issue]
input short: bool

nums = lists.range(first, first + 5)
pages = each nums -> issue_page_at(owner=owner, repo=repo, page=item)
    parallel 5
output issues = issues + pages.map(p, p.items).flatten()
output short = short or pages.exists(p, size(p.items) < 100)
output first = first + 5
output owner = owner
output repo = repo

flow issue_page_at "One page of issues"
input owner: string
input repo: string
input page: int
res = hero_forge_api_server.issue.issue_list(req={owner=owner, repo=repo, state='all', limit=100, page=page, brief=true})
output items = res
```

Waves of pages are for a long list (the issues of a repository). A
short list per item (the comments of one issue, the labels of one repository)
is ONE call with the largest `limit` inside the per-item helper:
`comments = hero_forge_api_server.issue.issue_comment_list(req={owner=owner, repo=repo, number=number, limit=100})`.
It is complete when it comes back shorter than `limit`. Never `each
lists.range(...)` inside a helper that runs per item: 30 issues would make
150 calls.

For several repositories, call this helper per repository
(`each repos -> all_issues(owner=..., repo=...)`, `parallel 3`). Never page
one page per `loop` round (`page` in, `page + 1` out): read waves as above.

**Repeat until something is true** (wait for a job, poll a status): a `loop`
whose state the helper returns; `item` is that state in `until`, and the
first call's arguments are values, never `item`.

```hflow
flow wait_job "Wait until a job has finished"
input sid: string

done = loop poll_job(sid=sid, status='') until item.status == 'succeeded' or item.status == 'failed'
    max 20
    delay 5s
output status = done.status

flow poll_job "Status of one job"
input sid: string
input status: string
job = hero_proc.jobs.job_get(sid=sid)
output sid = sid
output status = string(job.status)
```

The helper's inputs are the loop state. It must output **every** state input
again, with the same name and the same type (an `int` output cannot feed a
`u32` input), and `until` reads only those outputs (`item.<name>`). `max` is
required and already limits the tries: do not count them yourself.

Modifiers go on indented lines under a step: `parallel 4`, `mode collect`,
`max 20`, `delay 5s`, `timeout 30s`, `retry 3 backoff 1s`.

## Reading the domain files

The `#` comment on a method and on a type says what each value is: use it.

- A name of a collection, book, theme, scratchpad or job **must already
  exist**, or is **created by the method the comment names**: take it from the
  request, or read it from that method's result (`ack.collection` is a name;
  `ack.collection_path` is a path, not a name). Never invent one.
- A string listed with allowed values takes exactly one of them. `theme=''` is
  the default theme, never `'default'`.
- A result with `ok` and `error` fields: when `ok` is false nothing was done.
  Never read its `job_id` or another id before checking `ok`: a blank id fails
  the next step with a confusing message. Guard it (a condition, or `validate`
  on the field); better, prefer methods that raise an error.
- A method commented **SLOW**, or **ASYNC** with a poll method, gets
  `timeout 300s` on its step: the default step timeout is 30 s and a slow call
  is cut off.

## When the checker refuses

| Code | Fix |
|---|---|
| `UNKNOWN_METHOD`, `UNKNOWN_ARG`, `UNKNOWN_FIELD` | use only names from the files |
| `MISSING_ARG`, `MISSING_FIELD` | pass every required argument and field |
| `TYPE_MISMATCH` | convert (`int(x)`, `string(x)`) or `validate x as T` |
| `OPTIONAL_VALUE`, `NULLABLE_VALUE`, `EMPTY_LIST_INDEX` | guard it (table above) |
| `LITERAL_INVALID` | an enum takes one of its listed values; an id must look like one |
| `CEL_SYNTAX` | records `{k=v}`, text quoted, no `[]`/`{}` as ternary defaults |
| `expected a step` | assign every call, name every output, start with `flow` |
| `FOREACHBODY` | `each`/`loop` need the helper Flow in the same file |
| `NAME_CLASH` | a step and an input never share a name |
| `DOC_INVALID` (step id, unknown type) | names are `[a-z][a-z0-9_]*`; a flow declares no types of its own: an input is a built-in type (`string`, `int`, `[string]`) or a service type in full (`hero_forge_api_server/issue/Issue`) |
| `CEL_UNKNOWN_VAR` `item` | `item` exists inside `each`, `map`-like helpers and `until` only; a loop's first call takes values |
