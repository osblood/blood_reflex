## issue

A repository is addressed by `owner` and `repo`, never one `owner/repo`
string: split `lhumina_code/hero_agent` into `owner='lhumina_code'` and
`repo='hero_agent'`.

- `issue_list` returns ONE page of issues, newest first. Without `limit` that
  page holds 30, so a repository with more open issues looks like it has 30.
  Always set `limit=100`. To count issues or to read all of them, also page:
  read `page=1`, `page=2`, … and stop at the first page shorter than 100
  (a `loop` over pages, or a fixed few pages joined with `+` when the request
  is about a handful of repositories). The count is the size of all pages
  together, never of one page.
- State is `state='open'`, `'closed'` or `'all'`.
- Each issue carries `number`, `title`, `state`, `created_at` and
  `updated_at` (unix seconds), `labels`, `user` and `repository`
  (with `full_name`). "Oldest" sorts by `created_at`.
- Across several repositories: one `issue_list` per repository (an `each`
  over the repositories), then join the lists in an expression.

## repo

- `repo_list_mine` and `repo_list_by_org` return one page too: set `limit`
  and page the same way when the request is about all repositories.
