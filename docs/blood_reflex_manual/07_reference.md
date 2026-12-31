# Reference

## Commands

`hreflex` is the server and the command line.

| Command | What it does |
|---|---|
| `hreflex --start`, `--stop`, `--restart` | Through `hero_proc` |
| `hreflex --status` | Does it run? Ends with 0 for yes, 3 for no |
| `hreflex --health` | Asks the running service |
| `hreflex --logs -n 200 -f` | The last lines, and follow |
| `hreflex --server` | Run the server here, in the foreground |
| `hreflex --register`, `--delete` | Make it known to `hero_proc`, or take it out. Data stays |
| `hreflex --info`, `--version`, `--meta` | Who it is; which schemas, apps and flows it carries |
| `hreflex flow start <flow_sid>` | Start a stored flow and print the id of the run |
| `hreflex run <flows/x.hflow> key=value …` | In a repo with `config.toml`: store what changed, run one flow and follow it |
| `hreflex run --check` | The same repo: only check and store |
| `hreflex lib list`, `lib save` | The shared library of flows that such repos use |

The name of the file decides which service it is. The same program under the name `hero_reflex` is that service. So on a machine where it has taken that place, ask `hero_reflex --status`: `hreflex --status` looks for `blood_reflex` and says that it does not run.

`run` and `lib` were not tried for this book: what stands here is from the program itself.

## Domains

The address is `/local/<service>/api/<domain>/rpc` on the router. Every method takes at most one parameter, mostly called `req`. Root-object domains also expose standard OSIS CRUD methods such as `flow_list_full`, `flow_get`, and `schedule_find`. Full SVG data-model and RPC flow diagrams for all 14 domains appear in the *Service Schemas* chapter at the end of this manual.

| Domain | What it is for | Try |
|---|---|---|
| `define` | Flows: import, export, convert, rename, revisions | `flow_import`, `flow_export`, `flow_remove` |
| `check` | The compiler | `check_document`, `check_codes`, `check_autofix`, `check_expression` |
| `run` | Start, follow, stop | `run_flow`, `run_wait`, `run_report` |
| `schedule` | Timers | `schedule_save`, `cron_check` |
| `compose` | From plain words to a flow | `compose_ask`, `compose_trace` |
| `coordinator` | Large wishes, in parts | `coord_plan`, `coord_run` |
| `research` | What can be called | `catalog_search`, `catalog_tree`, `catalog_describe` |
| `cache` | Questions that already have a flow | `cache_lookup`, `cache_stats` |
| `ai_profile` | Which model for which step | `ai_profile_list`, `ai_profile_active_set` |
| `skills` | Texts that help the coordinator | `skill_list`, `skill_match` |
| `intent_gen` | Writes the sentences by which methods are found | `intent_status`, `intent_generate` |
| `logging` | A log for all services | `log_insert`, `log_find`, `log_follow` |
| `eventmgt` | Events, triggers and watchdogs | `event_raise`, `event_search`, `watchdog_ping` |
| `system` | State, limits, settings | `system_status`, `system_limits`, `system_agent_guide` |

```bash
reflex research catalog_describe '{"req":{"method_ids":["hero_proc/jobs/job_logs"],"node":"","full":false}}'
```

`system_agent_guide` gives a text for an agent that has to use Reflex.

## Limits

These are the values when nobody changed them. A flow can make its own tighter with a line `limits`, never looser.

| Limit | Value |
|---|--:|
| Runs at once | 64 |
| Steps at once in one run | 16 |
| Time for one call | 30 seconds |
| Time for one run | 24 hours |
| Steps in a flow | 1,000 |
| Items in one `each` | 10,000 |
| Flows inside flows | 8 deep |
| One value | 16 MB |
| Attempts for one step | 20 |

## Files

With the name `blood_reflex`, all in `~/hero/var`:

| Path | What |
|---|---|
| `blood_reflex/blood_reflex.sqlite` | Flows, plans, runs, schedules |
| `blood_reflex/runs/` | What each run got and gave |
| `blood_reflex/plan.key` | The key that signs the plans. Keep it with the rows |
| `sockets/local/blood_reflex/rpc_bin.sock` | Its one socket. It speaks no HTTP: the router does that |

With the name `hero_reflex` the rows are in `osis/hero_reflex.sqlite` and the rest in `hero_reflex/`, where the Rust service has them.
