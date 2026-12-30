## jobs

A service is addressed by its `sid`, which is its exact registered name
(`service_status(sid: "hero_db_server")`); never pass it as `name`. A job is
addressed by its `sid` too. The plural methods (`services_status_all`,
`services_restart_failed`, `services_start_all`, `services_stop_all`,
`services_tree`, `jobs_find`, `jobs_stop`, `jobs_delete`) are deprecated
aliases that answer in an old shape: never call them.

- Use the service name the request gives, as a literal. Never guess one,
  never use '' or a word like 'all' as a name. If the request works on one
  service and does not name it, declare `input service: string` with no
  default: the user is then asked.
- The state of a service is its `state` (pending, waiting_deps, blocked,
  starting, running, retrying, stopping, succeeded, failed, cancelled,
  inactive, unsupervised). "Down" or "broken" means failed or blocked;
  "crashlooping" means retrying, with `restarts` and `exit_code` saying why.
- For several services, call `service_status_all` once and filter the list
  in an expression. Do not call `service_status` once per service.
- To restart every failed service, call `service_restart_failed` (one call).
  To restart one, `service_restart` with its `sid`. Never use
  `service_stop_all`, `service_start_all`, `service_kill`, `job_clean`,
  `run_clean` or `job_purge` unless the request asks for exactly that.
- `job_query_info` filters by `service_sid`: use the sid hero_proc returned for
  that service, never a made-up one. Filter by state with `phase`, and set a
  sensible `limit` (e.g. 100 for a filtered view; when the request asks for
  every job's memory and CPU across all jobs, use `job_stats_list_full` or a
  limit large enough to cover `job_query_count`).
- The last log lines of one service: `service_logs` with
  `req: {sid: "<service name>", lines: <n>}` (at most 200 lines). `lines` is
  an `i32`: write the count as a literal
  (`hero_proc.jobs.service_logs(req={sid=service, lines=10})`), or, when it
  comes from an input or a step, validate the request first:
  `req = validate {'sid': service, 'lines': count} as hero_proc/jobs/LogsTailInput`
  then `hero_proc.jobs.service_logs(req=req)`. Of one job: `job_logs` with its `sid`. Why a service does
  not start: `service_why_blocked`. Why a job waits: `job_why_waiting`.

> A service is named by its exact name, as `hero_proc` lists it. To see which
> exist, ask "show the status of all services", then ask again naming the one
> you want.

## logs

This domain searches log entries across all sources. For the last lines of
one service or one job, use `jobs` (`service_logs`, `job_logs`) instead.

- `LogFilter` has no text field: narrow by `src` (a dotted source prefix,
  `*` allowed; `log_sources` lists them), a time window (`epoch_from`,
  `epoch_to`), `error_only` or a minimum level. Filter on content in an
  expression afterwards.
- Always set `limit` (at most 200 entries); the default is 1000.
- Never call `log_delete`, `log_insert` or `log_insert_batch` unless the
  request asks for exactly that.
