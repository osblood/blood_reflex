# When it does not work

| What you see | What it is |
|---|---|
| `hreflex --status` says no, but flows run | An older program `hero_reflex` runs them. `make take-over` in the repo lets `hreflex` do it |
| Navigator shows **Router offline** or 0 methods | `hero_router` is stopped or unreachable on `rpc_bin.sock`. Start `hero_router`, then click **Settings → Catalog → Rescan** |
| `UNKNOWN_METHOD` for a method that exists | The router does not know that service yet. Check whether it is running; `system_status` shows how many services and methods the catalog has and any `error` |
| A flow `<service>/flows/<flow>` is not found | The service is not running, or `hero_router` is older than 29 December 2026, 17:40 |
| `MUTATING_NOT_ALLOWED`, `SERVICE_NOT_ALLOWED` | The caller set a safety fence (`allow_mutating: false` or `allow_services`). Reflex is enforcing it as intended |
| `only this box itself and its administrators may start or schedule flows` | You are calling as a non-admin identity |
| Schedule fired at the wrong hour | All cron schedules run in **UTC**, not local time. Verify upcoming fire times with `schedule.cron_check` or in the Navigator Schedules form |
| `loop did not converge in 10 iterations` | The `until` condition did not become true within `max`. Raise `max` or `delay` |
| A run ends as `unknown` | A non-idempotent call was interrupted before answering. Inspect the target service before retrying |
| `run … is … but not active in this daemon; call system_recover` | Call `system.system_recover` to reconcile interrupted runs |
| A run from yesterday is gone | Completed runs are pruned after 24 hours by default: raise `history_keep_hours` via `system.system_limits_set` (see [Run and follow](05_run_and_follow.md)) |
| Asking in plain words fails while flows run fine | No AI model is configured on `hero_router`, or the active profile has an error. Inspect **Debug** in Navigator or call `compose.compose_trace` |
| Service refuses to start and mentions `plan.key` | The signing key file exists but cannot be read. Fix its ownership/permissions—do not delete it or all stored plans become void |

`hreflex --logs` has what the server said. `run_report` has what one run did.

## What does not work yet, or was never tried

- **Search by meaning**, in the cache of asks and in the catalogue, was only tested with made-up vectors. No embedder ran here.
- **`make give-back`** was never tried.
- **Event rules** of a Rust service, and those that other Heroes send, are not carried over.
- It ran in place of the Rust service on one machine, since 30 December 2026. That is not long.

## Test it

```bash
make check                # what must be good before a push: made files, linter, unit tests
make test-integration     # against the service that runs here (first: make run)
make test-compat          # Blood and Rust: the same answers. Needs the Rust program
```

## Licence

Apache License 2.0. Copyright 2026 Incubaid NV, Belgium. What the app holds from others, such as the libraries of the language Blood, is in [THIRD_PARTY.md](https://forge.ourworld.tf/blood_code/blood_reflex/src/branch/development/THIRD_PARTY.md) with its licences.

Questions and mistakes: [the repo](https://forge.ourworld.tf/blood_code/blood_reflex). More about Blood OS: [bloodos.twin.tf](https://bloodos.twin.tf/).

<!-- mdbooklet:page-break -->
