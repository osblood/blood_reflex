# Ask in plain words

**You say what you want, a model writes the flow, the compiler checks it, and Reflex runs it.** The model gets your question and the list of methods. It does not get the answers of your services, but for two cases: when you ask it to judge the outcome (`expect`), and when a run fails and the error goes back to it.

<!-- mdbooklet:image width="100%" align="center" caption="Ask view in Hero Navigator: pick a persona, AI profile, cache mode, expected outcome, and execution depth (compile, compile & run, or compile, run & show)." -->
![Ask and Compose form in Hero Navigator](img/01_ask_compose.png)

```bash
reflex compose compose_ask '{"req":{
  "request": "How many jobs of hero_proc failed, and what are their names?",
  "mode": "compile", "allow_mutating": false, "cache": "off",
  "persona":"", "expect":"", "verify":false, "show_tips":"", "fixes":0, "corrections":0,
  "templates":0, "profile":"", "draft_model":"", "cache_ns":""}}' | jq -r '.status, .flow, .cost_usd'
```

This is what came back when we asked it, on 30 December 2026:

```hflow
flow failed_jobs "How many hero_proc jobs failed, and their names"

jobs = hero_proc.jobs.job_list_full()
failed = jobs.filter(j, j.status == 'failed')

output count = size(failed)
output names = failed.map(j, {sid=j.sid, name=has(j.name) ? j.name : ''})
```

It took 1.9 seconds and cost 0.7 cents, with four calls to one small model. That is one question on one day, not a promise: a harder one takes more rounds. Look how it dealt with a job without a name. It had to: the compiler would have refused it.

## How far it may go

| `mode` | What you get |
|---|---|
| `compile` | The flow. Nothing is run |
| `run` | The flow, stored, and its result |
| `show` | The result as a page. A model writes the layout, from the types only, not from the values |

When the compiler refuses a draft, the answer goes back to the model and it tries again: three times, unless the profile or `fixes` says otherwise. In `expect` you can say what a good answer looks like. Then a model also judges the flow, and what came out of the run.

## The next time

A flow that you like is better kept than asked for again. Store it, and start it with other inputs: from then on no model is needed.

Reflex can also find by itself that a new question fits an old flow. That is the cache of asks. It finds a question that is the same, also with another name or number in it. To find one that only *means* the same, it needs a model that makes vectors (an embedder) at the router. **We have not tried that part live**: no embedder ran on our machine. `system_status` says `cache_enabled` and `embedder_available`.

## Which models

A *profile* says which model does which step: understand the request, write, repair, judge. There are seven in the program (`reflex`, `local`, `haiku`, `deepseek`, `mercury`, `qwen`, `sovereign`), and `ai_profile.ai_profile_list` shows them. The models themselves, and the keys for them, are kept by `hero_router`. Without a model Reflex still checks and runs flows; only asking does not work.

## It may only read

`"allow_mutating": false` is the limit for an agent that works without a person. It holds for `compose_ask`, `run_flow` and `run_start`, and in all of them the compiler applies it, not the model. We tried to start the flow `test_roundtrip` of [Write a flow](03_write_a_flow.md) with it. Nothing was started:

```text
MUTATING_NOT_ALLOWED stored: hero_db/kvs/redis_set changes something (effect mutating); this flow may only read
MUTATING_NOT_ALLOWED cleanup: hero_db/kvs/redis_del changes something (effect mutating); this flow may only read
```

Know these four things about it:

- **Without it, an ask and a run may change things.** The default is that they may. Whoever builds an agent has to set it.
- **What counts as reading?** What the contract of a method says. When it says nothing, Reflex looks at the words in the name: `list` reads, `delete` changes. A name that it does not know counts as a change. So the limit is as good as the contracts of your services. An administrator can correct a method with a rule of his own.
- **It cannot be got around through Reflex itself.** A flow with a limit may not call `hero_reflex`, but for the search in the catalogue.
- **"Done" does not mean that your wish was fulfilled.** We asked for "delete the key test_manual_key" with this limit on. The status was `done`, and the flow was called `delete_key`. But its only call asks whether the key exists. It would delete nothing, as it should be. Read the flow, not its title.

`allow_services` and `allow_methods` make the circle smaller still.

## Your data stays away from models

With `"contract_only": true` an ask is *sealed*. The model sees names and types, never a value; the result says that it worked, not what came out; and the flow may not call a service that gives data to a model. You read the result yourself with `run_payload`. The same for a run by hand is `sealed: true`. The list of those services is the setting `REFLEX_AI_SERVICES`.

## Bigger jobs

The domain `coordinator` cuts a large wish into parts, compiles parallel subflows for each, and synthesizes a top-level flow or runs adaptive waves. `coord_plan` shows the plan first, `coord_run` executes end-to-end, and `coord_approve` lets a gated plan proceed once you review it. Here a model inspects results between waves unless the wish is `contract_only`.

<!-- mdbooklet:image width="100%" align="center" caption="Coordinator view in Hero Navigator: configure execution mode, model tier, cost cap, mutation safety, and approval gate before running multi-service workflows." -->
![Multi-flow Coordinator view in Hero Navigator](img/07_coordinator.png)
