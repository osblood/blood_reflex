# Run and follow

**`run_flow` checks a stored flow again and starts it. You get the id of a run at once, and follow it with that.** The check is done each time because a service may have changed since.

## Start

```bash
reflex run run_flow '{"req":{"flow_sid":"1i501","inputs":"{\"name\":\"Ada\"}","label":"by hand"}}'
```

When it does not start, `started` is false and `errors` says why. More fields that you can give:

| Field | What it does |
|---|---|
| `allow_mutating: false` | Refuse everything that changes something: see [the limits](06_ask_in_plain_words.md) |
| `allow_services`, `allow_methods` | Only these, such as `["hero_proc"]` or `["hero_proc/jobs/*"]` |
| `sealed: true` | Refuse every service that gives data to a model |
| `node` | Run the calls on another Hero |

From a script on the machine itself, `hero_reflex flow start 1i501` does the same and prints the id. It reads the inputs from `FLOW_INPUTS`. When the program runs under its own name, that is `hreflex flow start`.

## Follow

| You want | Method of the domain `run` |
|---|---|
| Wait for the end, 30 seconds at most in one call | `run_wait` |
| Where it is now | `run_get` |
| Every step with its state | `run_inspect` |
| What happened, in order | `run_events` |
| The same as a stream | `run_follow` |
| One page of text about all of it | `run_report` |
| The whole result, when it is long | `run_payload` with `outputs.ref` |
| Stop, and clean up | `run_cancel` |
| Stop now, without cleaning up | `run_kill` |
| The same again | `run_rerun` |

`run_report` is the best start when something went wrong:

```bash
reflex run run_report '{"run_sid":"1bgn"}' | jq -r .text
```

<!-- mdbooklet:image width="100%" align="center" caption="Run Inspector in Hero Navigator: click any step in the execution graph to inspect attempts, timing, inputs, and outputs, or open the full text report." -->
![Run Inspector and live step graph in Hero Navigator](img/04_runs_detail.png)

## How a run ends

| Status | Meaning |
|---|---|
| `succeeded` | All is done |
| `failed` | A step failed and nothing dealt with it. `failed_step` and `error` say which and why |
| `cancelled` | Somebody stopped it |
| `unknown` | A call was sent and no answer came, and it may not be done twice. **Look before you start it again** |

## Runs are kept for one day

Every hour Reflex deletes ended runs older than 24 hours, together with plans that nothing uses and old revisions of flows. Flows and schedules stay. To keep them longer, raise `history_keep_hours` with `system.system_limits_set` (0 means one day, not for ever). It takes the whole set of limits, so read `system_limits` first, and only this Hero itself or an administrator may do it.

## On a timer

A schedule starts a stored flow by the clock. Times are in **UTC**. Open **Schedules → New schedule** in Hero Navigator to configure a flow with live cron validation and next-fire previews, or create one over RPC.

<!-- mdbooklet:image width="100%" align="center" caption="Schedules view in Hero Navigator: configure a 5-field UTC cron expression or interval with live next-fire previews, JSON/OTOML inputs, and tags." -->
![Schedules editor with live UTC cron preview in Hero Navigator](img/05_schedules.png)

This RPC call creates a schedule that runs Monday through Friday at 07:00 UTC:

```bash
reflex schedule schedule_save '{"req":{
  "name":   "test_morning",
  "flow":   "test_hello",
  "inputs": "{\"name\":\"team\"}",
  "policy": {"cron":"0 7 * * 1-5", "interval_ms":0, "start_time":0, "end_time":0}}}'

reflex schedule schedule_next    '{"req":{"name":"test_morning","count":2}}'   # the next two times
reflex schedule schedule_trigger '{"name":"test_morning"}'                     # now, to try it: gives the id of the run
reflex schedule schedule_remove  '{"name":"test_morning"}'
```

- Five fields are as in a crontab: 1 is Monday. **With six or seven fields 1 is Sunday.** `schedule.cron_check` tells you the next times of a line without storing anything.
- In place of `cron` you can give `interval_ms`. It starts at once and then again after each interval.
- One schedule has at most one run at a time, unless you set `nr_of_instances`.
- Its runs have the label `schedule:<name>`. When a start was refused, `last_status` is `refused` and `last_error` says why.
