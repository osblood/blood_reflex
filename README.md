# blood_reflex

**Think once, check it, and then just run it.** Reflex turns a request into a small program made only of calls to your services, checks that program before it starts, and runs it without a model.

![The flow editor: the text of a flow, its steps, and the answer of the compiler](docs/blood_reflex_manual/images/reflex-editor.webp)

An agent that thinks at each step is slow, costs money each time, and does it a bit differently each time. Here a model writes a *flow* once, or you write it yourself. The compiler refuses a method that does not exist, a value that may be missing, and a call that the caller may not make. What it lets through runs side by side where it can, tries again where that is safe, and leaves a report.

```
flow company_check "Check every company"

companies = blood_business.crm.company_list_full()
deals = blood_business.deals.deal_list_full()
likely = deals.filter(d, has(d.probability) && d.probability >= 50)

output names = companies.map(c, c.name)
output coming_in = likely.map(d, d.name)
```

This is the service hero_reflex of Hero OS written in the language [Blood](https://github.com/anomalyco/blood). It has the same schemas, method ids and stored rows as the Rust service, so callers cannot tell them apart. It can take the place of hero_reflex: see [below](#in-the-place-of-hero_reflex).

**Read more:** [the manual](docs/blood_reflex_manual/01_what_it_is.md), also as [one page to download](ebook/blood-reflex-ebook.html), and [the page on the website](https://bloodos.twin.tf/programs/hreflex/).

## Quick start

It needs a Hero with hero_router (of 29 December 2026, 17:40 or later: with an older one the flows that services carry are not found) and hero_proc, and [blood_lib](https://forge.ourworld.tf/blood_code/blood_lib) and [blood_oschema](https://forge.ourworld.tf/blood_code/blood_oschema) beside this repo.

    make setup              # looks whether Blood 0.0.29 and the tools are there, and installs what is missing
    make run                # builds hreflex, puts it in ~/hero/bin and starts it, as the service blood_reflex
    hreflex --health
    hreflex --logs -f
    hreflex --stop

The manual goes on from there: [a first flow](docs/blood_reflex_manual/02_start.md), [the language](docs/blood_reflex_manual/03_write_a_flow.md), [errors and their repair](docs/blood_reflex_manual/04_when_the_compiler_says_no.md), [all commands](docs/blood_reflex_manual/07_reference.md).

## How far it is

Since 30 December 2026 it does the real work of hero_reflex on one of our own machines. The version is 0.1.0, and that is not long. All fourteen domains answer:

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

Not there, or never tried: search by meaning with a real embedder, `make give-back`, and event rules, which are not carried over from the Rust service.

## Build and test

    make build                          # target/hreflex
    make check                          # what must be good before a push
    make manual                         # the ebook, from docs/blood_reflex_manual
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

After that the program is still `hreflex`, also in hero_proc, and it is the service `hero_reflex`: its name, its sockets, its rows (`osis/hero_reflex.sqlite`), its log and its `plan.key`. The file `~/hero/var/blood_reflex/in_place` says so. `hlab service hreflex restart` restarts it. No program `hero_reflex` is left: the one that was there is in `~/hero/var/hero_reflex_rust`. What installs hero_reflex again (`lab build hero_reflex --restart`, `lab service hero_reflex update`) brings the Rust program back.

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

## What is where

| Folder | What it holds |
|---|---|
| `services/hero_reflex` | the contract: the schemas, the apps for Navigator and the flows that go into the program. A copy of the one in hero_reflex |
| `server` | the program: `<domain>_live.blood` are the methods, `compile_*` the compiler, `run_*` the runs |
| `lib` | the languages hflow, pyflow and jsflow, the expressions (`cel`), the types and the log. `lib.own` names those that are written here; `make libs` brings the others |
| `persona`, `skills`, `coordinator`, `cache`, `itenv` | texts and flows that go into the program |
| `compatibility_test`, `integration_test`, `integration_tests` | beside Rust; the installed service; whole Heroes in containers |
| `docs`, `ebook` | the manual and the measurements |

## How a run works

One task drives a run and holds all that it knows; only the calls are tasks of their own. What a call will do is on the disk before it is sent (`run_journal.blood`), so after a crash (`run_recover.blood`) it is known what may be sent again. Connections, sessions and the interfaces of services are shared by all runs (`run_links.blood`). `lib/json_wire` is the one of blood_router.

## Related

[blood_router](https://forge.ourworld.tf/blood_code/blood_router), [blood_lib](https://forge.ourworld.tf/blood_code/blood_lib), [blood_navigator](https://forge.ourworld.tf/blood_code/blood_navigator) (the window), hero_reflex (the Rust service), and [blood_home](https://forge.ourworld.tf/blood_code/blood_home) for all of Blood OS.

## Licence

Apache License 2.0, see [LICENSE](LICENSE). Copyright 2026 Incubaid NV, Belgium. What comes from others is in [NOTICE](NOTICE) and [THIRD_PARTY.md](THIRD_PARTY.md).
