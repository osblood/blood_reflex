# blood_reflex

hero_reflex written in Blood: it turns a request into a checked flow and runs it. It has the same schemas, method ids and stored rows as the Rust service, so callers cannot tell them apart. It can take the place of hero_reflex: see [below](#in-the-place-of-hero_reflex).

| Domain | State |
|---|---|
| skills, ai_profile | done |
| system | done |
| schedule | done |
| research, domains, knowledge | done. The search by meaning was only tested with made-up vectors |
| define | done. Finding a checked flow by meaning is not compared with Rust: no embedder ran here |
| check | done: the compiler, signed plans, repair with and without a model, completion |
| logging, eventmgt | done; of these only the lines of runs were compared with Rust |
| run | done |
| compose | all of it |
| cache | done. Hits by meaning are not compared with Rust, for the same reason |
| intent_gen | done, with the same remark |
| coordinator | done |


## Build and test

    make build                          # target/hreflex
    make check
    blood test server/schedule_tests.blood
    compatibility_test/compare.py       # the same calls to the Rust service and to this one
    compatibility_test/flows.py         # every stored flow, its text compared byte for byte
    compatibility_test/checks.py --broken   # every stored flow checked by both, also with a mistake put in
    compatibility_test/changes.py       # the same changes of test flows in both; it deletes them again
    compatibility_test/runs.py          # the same flows run in both: ends, steps, events, payloads; it deletes them again
    compatibility_test/runlogs.py       # what a run writes in the log
    compatibility_test/caches.py        # the cache of asks and the checked flows
    compatibility_test/commands.py      # the command `flow start`
    compatibility_test/timers.py        # schedules here that start real runs
    compatibility_test/resets.py        # takes everything away from the one under test
    compatibility_test/restarts.py      # runs here that are stopped, killed, or cut off by a crash
    compatibility_test/plans.py         # the plans that Rust stored, against those made here
    compatibility_test/speed.py         # which is faster, in a bit over a minute; --save keeps the numbers
    compatibility_test/speed.py a=PROGRAM b=PROGRAM   # other builds of the Rust service, all beside this one

The comparisons need a running hero_router, `../blood_router/target/hrouter` and `bwrap`. They start both services themselves, each with files of its own, and remove those again: this one as `test_blood_reflex`, the Rust one as `test_hero_reflex_rust` (see `compatibility_test/service.py`). The hero_reflex of this Hero is only read, for its flows and runs. The Rust program is `~/hero/var/hero_reflex_rust/hero_reflex_release`, or the one in `HERO_REFLEX_RUST`. To make it again, in `../hero_reflex`:

    lab build . --release --no-farm --package hero_reflex_server
    cp "$(lab builder target-dir)/release/hero_reflex" ~/hero/var/hero_reflex_rust/hero_reflex_release

## Fast enough?

Side by side with two release builds of the Rust service:

- [docs/speed.md](docs/speed.md), by `compatibility_test/speed.py` (a bit over a minute): the small one, to repeat after a change. Compare how many times faster Blood is; the numbers themselves go with the work on the machine.
- [docs/performance.md](docs/performance.md), by `integration_tests/e2e/performance/report.py` (some 15 minutes): the same speed for a ping, 1.3 to 10 times as many runs per second, and a third of the memory of the glibc build after the load, but more than the musl build.
- [docs/stability.md](docs/stability.md), by `integration_tests/e2e/stability/report.py` (some 30 minutes): a long mixed load, `kill -9` under load, too many callers. No wrong answer and no lost flow. The low number for 128 pings at once there did not come back when both were measured in turns on the same machine: then they were equal.

## In the place of hero_reflex

    compatibility_test/takeover.py      # first: the same on a copy of all live files
    make take-over                      # and make give-back for the way back

A program file with the name `hero_reflex` is that service: its name, its sockets, its rows (`osis/hero_reflex.sqlite`), its log and its `plan.key`. `lab service hero_reflex --restart` then restarts this one. What installs hero_reflex again (`lab build hero_reflex --restart`, `lab service hero_reflex update`) brings the Rust program back.

Not carried over: event rules (triggers, watchdogs). Rust keeps those in `osis/hero_logger.sqlite`, this service keeps them with its other rows. There is no `rpc.sock`: HTTP goes through hero_router.

## Where it differs from Rust

- The text of an error in broken JSON or OTOML, and of a word that is not one of a list, is shorter. Code and place are the same.
- A signing key (`plan.key`) that is there and cannot be read stops the start. Rust writes a new one, and all stored plans are void.
- A call that waits for its turn is not sent any more when its run is told to stop. Rust still sends it.
- When a step that runs a flow is killed, its open calls become `unknown` and the step itself `cancelled`. In Rust the step is `unknown` too.
- A step of a fan-out whose inputs fail closes the rounds that still go on.
- At most 96 runs go on at once; the others wait as `queued`. `max_runs_active` (64 when nobody set it) comes first.
- The ids of runs come from the same file as those of the Rust service, 64 at a time. When both start at the very same moment they could take the same ones: run one of the two.
- The hourly cleanup and the daily sweep of `scratch/runs` begin an hour after the start, so a short test leaves the common folder alone. Rust sweeps at the start.
- With `parallel 1` and `mode fail_fast` Rust now and then still begins the next round after a failure. Here it never does.
- jsflow and pyflow: a number above 4294967295 is refused. Where Rust's order comes from a hash map (the steps that a `join` waits for, `try` in the middle of a pyflow, several unknown `Args:`), here it is always the same one. A pyflow with `\N{NAME}` in a text, or with 400 brackets in each other, is refused.
- A persona has no fetched instructions (`meta/domain_instructions_fetch`): the library has none, in Rust neither. The library is read for each ask, not once.
- Completion (`check_complete`): in a text without any line of code Rust answers with an error, here there is an answer.
- Templates of pages: at most 500 operators or filters in one tag, 600 nested blocks, and a macro that calls itself 75 times. `debug()` prints nothing. Footnotes only at the top level.
- The cache of asks: at most 12 lessons are learned at once in the background, the others wait.
- intent_gen: at most 32 domains at once, whatever `concurrency` says. Cancel ends the run at once; a model call under way is not cut off, and nobody reads its answer.
- Knowledge: stored vectors are not packed (both services read both forms). Links that are dropped are told on stderr. A reset is skipped while it is being built.
- coordinator: when a sub-step crashes, that is not caught. Domains in a text come in the order they were found. As in Rust, a session with `contract_only` and more than one task always ends as failed, because a sealed run shows no outputs.
- `run` and `lib` in a checkout: the texts of TOML errors differ, an answer may be 64 MB (256 MB over HTTP), and the note of a stored library flow has the version of this program.

## Needs

- A hero_router of 29 December 2026, 17:40 or later. With an older one the flows that services carry are not found.

## How a run works

One task drives a run and holds all that it knows; only the calls are tasks of their own. What a call will do is on the disk before it is sent (`run_journal.blood`), so after a crash (`run_recover.blood`) it is known what may be sent again. Connections, sessions and the interfaces of services are shared by all runs (`run_links.blood`). `lib/json_wire` is the one of blood_router.

## Licence

Apache License 2.0, see [LICENSE](LICENSE). Copyright 2026 Incubaid NV, Belgium. What comes from others is in [NOTICE](NOTICE).
