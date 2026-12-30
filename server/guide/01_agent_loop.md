# The Agent Loop

An agent builds a flow in a narrowing loop. It never loads a catalog, and it never invents a method, field or conversion. hero_reflex keeps no catalog of its own: every answer about what can be called comes from hero_router's `catalog` and `intent` domains, read when it is asked for.

![The agent loop](../images/agents_loop.svg)

## Steps

0. **Know what is there.** The agent guide lists the services of this node from hero_router's catalog. Split the goal into parts, each one thing a single service domain does.
1. **Find.** Call `catalog_search` with `text` for each part. hero_router ranks methods by their purposes (`intent_match`); `service` / `domain` narrow it, `limit` caps it (default 10, at most 50). A hit with `redirect` says where to look instead.
2. **Only if unsure:** browse with `catalog_tree` (`""` = nodes, `local` = services, `local/<service>` = domains, `local/<service>/<domain>` = methods).
3. **Pin.** Call `catalog_describe` with the `method_ids` you chose: compact signatures and every type they use. `node` reads a remote node's contracts.
4. **Draft.** Write hflow or tomlflow (cheat sheet below) with only those methods.
5. **Check.** Call `check_document` with `format` and `content`. Apply each diagnostic's `fixes`, or repair from `suggestion`, then check again. A valid result carries `plan_sid`.
6. **Run.** Call `run_start(plan_sid)`, but only when the task authorizes execution. Without a person's approval pass `allow_mutating: false`: the run is then refused when the plan calls anything mutating.
7. **Observe.** Use `run_inspect`, then `run_events` from the cursor (`after_seq` = the last `next_seq`), then `run_payload` for the details you need.

Or hand the whole request to `compose_ask` (mode `run`, `allow_mutating: false` unless a person approved) and get the flow, its run and an `outcome` (`outputs_json`, `failed_steps`, `partial`, `changed`) back in one call. `compose_persona` only writes the checked flow. `run_visualize` turns a succeeded run's output into a page.

## Rules

- hero_router's catalog is the only source of what can be called.
- Treat `effect: mutating` or `unknown` as dangerous. Run it only with authorization. `allow_mutating: false` on `run_flow` (check and run), `run_start` and `compose_ask` makes hero_reflex enforce this (`MUTATING_NOT_ALLOWED`).
- Never retry by starting a new run while a step is `unknown`, or after a run that changed something, even one that succeeded and was judged wrong. Report the uncertainty instead.
- When every failed step failed with error class `contract` (the service's reply broke its own declared type), do not rewrite the flow: the service is at fault. `compose_ask` stops there by itself.

`system_agent_guide()` returns this loop and the MCP tool set as one skill.
