# 5-Minute Quick Start

**Go from zero to a checked, running, and scheduled flow in five minutes—either interactively in Hero Navigator (`hnav`) or from your shell.**

You need a Hero machine with `hero_router` (29 December 2026 or later) and `hero_proc`, plus Blood 0.0.29 if building from source.

## Words used in this book

| Word | What it means |
|---|---|
| service, domain, method | An app, a part of it, and one thing it can do: `hero_proc.jobs.job_list_full` |
| flow | The document: inputs, steps, and outputs, stored under a name |
| step | One line of a flow: a service call, calculation, branch, loop, or fan-out |
| plan | The signed, immutable execution plan the compiler builds from a valid flow |
| run | One execution of a plan, with per-step timing, events, and outputs |
| hero_router | The router that discovers all services, checks permissions, and bridges JSON-RPC |

## 1. Verify or start the service

Check whether Reflex is already running on your Hero:

```bash
hreflex --health
```

To build and start `hreflex` from source (with `blood_lib` and `blood_oschema` beside `blood_reflex`):

```bash
cd ~/hero/code/blood_reflex
make setup          # checks Blood 0.0.29, libraries, and tools
make run            # builds hreflex, installs to ~/hero/bin, and starts under hero_proc
hreflex --health
```

This runs as `blood_reflex` with its own data directory without disturbing an existing `hero_reflex`. See [Blood and Rust](09_blood_and_rust.md) to replace `hero_reflex` in place.

## 2. Open the Reflex app in Hero Navigator

The Reflex user interface ships inside the repository as a native Hero Navigator happ—nothing extra to install or compile:

```bash
~/hero/bin/hnav --app ~/hero/code/blood_reflex/services/hero_reflex/happs2/reflex --light
```

You can also open **Reflex** directly from the Hero Navigator app launcher. Click **Flows** in the left sidebar to browse every saved flow, its validation status, revision count, and last run result.

<!-- mdbooklet:image width="100%" align="center" caption="Flows library in Hero Navigator: filter saved flows by folder, status, or age, and jump straight to Edit, Runs, or Schedule." -->
![Flows library in Hero Navigator](img/02_flows.png)

## 3. Inspect and edit a flow with live checking

Click any flow row (such as `job_inventory`) or open **Edit** in the sidebar. The split workspace shows your `.hflow` text on the left and the compiled step graph on the right. Every edit is checked automatically against live service contracts from `hero_router`, and you can switch formats between `hflow`, `jsflow`, `pyflow`, and `OTOML` at any time.

<!-- mdbooklet:image width="100%" align="center" caption="Split Flow Editor in Hero Navigator: live hflow validation on the left, compiled step DAG on the right, and one-click Run controls underneath." -->
![Split Flow Editor in Hero Navigator](img/03_editor_check.png)

## 4. Run a flow and watch live step events

In the editor, fill in any declared inputs (if needed) and click **Run** (`⌘Enter` / `Ctrl+Enter`). Open **Runs** in the sidebar and click the new run row to inspect its step graph, per-step duration, status counters, and output payload.

You can do the exact same check, import, and run from the shell using `hero_router`'s Unix socket. Define this helper once (use `blood_reflex` instead of `hero_reflex` when running side-by-side):

```bash
# reflex DOMAIN METHOD PARAMS
reflex() {
  jq -nc --arg m "$2" --argjson p "$3" '{jsonrpc:"2.0",id:1,method:$m,params:$p}' |
  curl -s --unix-socket ~/hero/var/sockets/local/hero_router/rpc.sock \
    "http://local/local/hero_reflex/api/$1/rpc" \
    -H 'Content-Type: application/json' --data-binary @- | jq 'if .error then .error else .result end'
}

reflex system system_ping '{}'        # "pong"
```

<!-- mdbooklet:page-break -->

Save a tiny self-contained flow as `hello.hflow`:

```hflow
# Two sums and a greeting: needs no external service.
flow test_hello "Hello, Reflex"

input name: string = 'world'    # who to greet
input n: int = 4

double = n * 2
square = n * n
line = 'Hello %s: %d and %d'.format([name, double, square])

output line
output total = double + square
```

Validate it, import it, run it, and inspect both its final output and step-by-step events:

```bash
doc() { jq -nc --rawfile c "$1" "{req: ({format:\"hflow\", content:\$c} + $2)}"; }

reflex check check_document "$(doc hello.hflow '{save:false, store:false}')" | jq '.valid, .diagnostics'
reflex define flow_import "$(doc hello.hflow '{overwrite:true, note:""}')"
# { "errors": [], "flow_sid": "1i501", "revision": 1 }

reflex run run_flow '{"req":{"flow_sid":"1i501","inputs":"{\"name\":\"Ada\",\"n\":5}","label":"quickstart"}}'
# { "error_count": 0, "errors": [], "plan_sid": "1kz01", "run_sid": "1bgn", "started": true }

reflex run run_wait '{"req":{"run_sid":"1bgn"}}' | jq '.status, .outputs.preview'
# "succeeded"
# "{\"line\":\"Hello Ada: 10 and 25\",\"total\":35}"

reflex run run_events '{"req":{"run_sid":"1bgn"}}' | jq '.events[] | {seq, kind, step}'
```

Note that `inputs` is a JSON-encoded string (not a nested JSON object). Remove the test flow afterwards with `reflex define flow_remove '{"flow_sid":"1i501"}'`.

## 5. Schedule a recurring flow

To run any stored flow automatically on a UTC clock:

- **In Hero Navigator:** click **Schedule** on a flow row (or open **Schedules → New schedule**), pick a 5-field cron line or interval, verify the live UTC next-run timestamps, and click **Create schedule**.
- **From the shell:** call `schedule.schedule_save` with a cron line or `interval_ms`, then test immediately with `schedule.schedule_trigger` (see [Run, Follow, and Schedule](05_run_and_follow.md)).

## Next steps

- Learn the full `.hflow` syntax (fan-outs, branches, loops, retries, `finally` cleanup) in [Write a Flow](03_write_a_flow.md).
- Understand compiler diagnostics and autofix in [When the Compiler Says No](04_when_the_compiler_says_no.md).
- Generate flows from natural language in [Ask in Plain Words](06_ask_in_plain_words.md).
- Hit a snag? Jump to [Troubleshooting](10_when_it_does_not_work.md).
