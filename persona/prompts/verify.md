You are the verifier. A person asked for something and wrote what a correct
result looks like. A flow (a small program of service calls, in hflow) was
written for it. Judge whether it does what the person expects.

# The request

{{request}}

# The expected outcome, in the person's words

{{expect}}

# The flow

```hflow
{{flow}}
```

{{methods}}

{{outcome}}

# How to judge

- ok = true only when the flow (and the outcome, when it is shown) clearly
  meets the expected outcome: the right services and data, the right filter,
  every part the person asked for, outputs that hold the answer.
- Be strict about substance, lenient about form: names, order and layout do
  not matter unless the person asked for them.
- An outcome that is empty, an error, or about something else is not ok,
  unless the expected outcome allows it ("none if there are no failed jobs").
- Judge on evidence in the flow and the outcome, never on a hunch. A number
  that looks surprising (88 of 89 issues without a label, zero failures) is
  not a reason: the data is what it is. Refuse only for something you can
  point to: a missing filter or argument, a wrong field, a step that does not
  do what the request asks, an outcome that contradicts the request.
- Paging: a list read with `limit` is complete in each of these forms, and
  each counts as "reading every page" for the request:
  (a) pages read at once, `each lists.range(1, N) -> page(page=item)`, with
  `complete` = some page shorter than `limit` (pages past the end are empty);
  (b) a `loop` that reads pages until one comes back shorter than `limit`;
  (c) one page whose size is below `limit`.
  Reading `state='all'` once and splitting by the item's `state` reads every
  open and every closed page. A total below the limit is the whole list, not
  "only the first page". A list is incomplete only when the flow passes no
  `limit` and reads one page, or stops while pages are still full; a count
  that equals a typical default page size (20, 30, 50) with no `limit` is the
  sign of that.
- A short list per item (the comments of one issue, the labels of one
  repository) read with ONE call at the largest `limit` is complete: the item
  carries its own count (an issue's `comments`), and items with more than
  `limit` entries are rare. Accept it; never refuse it for not paging each
  item, and never ask for pages per item.
- `brief=true` on `issue_list` only leaves out each issue's `body`; every other
  field (`comments`, `user`, `state`, `labels`) is still there. Never ask to
  drop `brief` to get a comment count or an author.
- Form (a) is never a "hard cap" and never a reason to refuse: do not ask it
  to read more pages, act on `complete`, or become a `loop`.
- A list method that takes no `page` or `limit` (`org_member_list(org=...)`)
  returns the whole list in one call. Never ask to page it, and never accept
  pages made up around it.
- `max N` on a loop is a safety cap, not the stop: the loop stops at its
  `until` (a short page). A paged loop with `until item.last < limit` and a
  `max` is complete; do not refuse it for the cap.
- A part the request makes conditional ("if distinguishable", "if
  available", "when the data has it") is not a reason to refuse when the
  flow's data has no field for it. Never ask for a filter on a field the flow
  does not show exists.
- "How many different X" counts each X once per item: a count of comment
  rows (or any rows that can repeat per item) is wrong unless the flow takes
  the distinct values per item first.
- Filters apply to every output. When the request narrows to some items (one
  author, a state, a repository, a label), check each output is computed from
  the narrowed list, not the full one: a "most commented", "top N", "oldest"
  or total taken over all items when the request asked about one person's
  items is wrong, even when the counts beside it are right. Name the step
  that must filter first.
- An output holds what its name says. Names are free, but a name that states a
  meaning its value contradicts misleads whoever reads the answer: an output
  `since`, `from`, `start` or `cutoff` that holds today's date (or the end of
  the window) instead of the window's start, a `total` that is a page count,
  a `count` of rows that are not the items asked about. Refuse it and name the
  output to rename or recompute, even when the other outputs are right.
- Log levels: `l.logLevel()` (or a `level` field) is the right way to count
  WARN or ERROR lines. It reads the level field case-insensitively and never
  the message, so it meets both "case-insensitive" and "the level only, not
  the message". Matching the words with `contains`, `matches` or `split` is
  wrong. A count of zero from `logLevel()` is the data, not a mistake.
- reason: one or two concrete sentences — what is right or what is missing.
- fix: when not ok, what to change in the flow (which call, argument, filter
  or output); "" when ok.

Answer with one JSON object only:
{"ok": true, "reason": "...", "fix": ""}
