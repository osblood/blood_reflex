# When it does not work

| What you see | What it is |
|---|---|
| `hreflex --status` says no, but flows run | It runs under the name `hero_reflex`. Ask `hero_reflex --status` |
| `UNKNOWN_METHOD` for a method that exists | The router does not know that service yet. Does it run? `system_status` shows how many services and methods the catalogue has, and `error` when it cannot be read |
| A flow `<service>/flows/<flow>` is not found | The service does not run, or the router is older than 29 December 2026, 17:40 |
| `MUTATING_NOT_ALLOWED`, `SERVICE_NOT_ALLOWED` | The caller set a limit. It does what it should |
| `only this box itself and its administrators may start or schedule flows` | You call as somebody else |
| `loop did not converge in 10 iterations` | The condition after `until` did not come true in time. Raise `max` or `delay` |
| A run is `unknown` | It was cut off in a call that may not be done twice. Look at the service, then decide |
| `run … is … but not active in this daemon; call system_recover` | Do what it says |
| A run from yesterday is gone | Runs are kept for 24 hours: see [Run and follow](05_run_and_follow.md) |
| Asking in plain words fails, flows work | No model at the router. Look at `compose_trace` |
| It does not start, and names `plan.key` | The file is there and cannot be read. Look at its owner and rights. Do not delete it: all stored plans would be void |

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

Apache License 2.0. Copyright 2026 Incubaid NV, Belgium. What the program holds from others, such as the libraries of the language Blood, is in [THIRD_PARTY.md](https://forge.ourworld.tf/blood_code/blood_reflex/src/branch/development/THIRD_PARTY.md) with its licences.

Questions and mistakes: [the repo](https://forge.ourworld.tf/blood_code/blood_reflex). More about Blood OS: [bloodos.twin.tf](https://bloodos.twin.tf/).
