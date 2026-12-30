# The `hflow` and `hview` Languages

Hero Reflex uses **`.hflow`** for all executable flows and **`.hview`** for all Hero Navigator app screens (`flow_apps/`). Always prefer these native languages.

## `hflow` Essentials
- **Header:** `flow <snake_name> "Title"` (optional `folder <name>`, `on_failure fail_fast | continue`).
- **Inputs & Outputs:**
  ```hflow
  input org: string = "lhumina"
  output total = size(items)
  ```
- **Parallelism by Default:** Any two steps without a data dependency or `after` edge run **in parallel** in `hero_reflex_executor`:
  ```hflow
  a = fetch_ci(org=org)
  b = audit_deps(org=org)
  rep = build_report(ci=a.failing, deps=b.outdated)
  ```
- **Subflows (`StepKind::Flow`):** Arguments MUST be named (`sub(x=val)`). Resolves inline `flow sub` in the same file first, then stored `Flow`s in OSIS.
- **Control Flow:**
  - `foreach items as it -> worker(item=it)` with `concurrency N`
  - `loop wait_done(sid=id, status="running") until item.status != "running"` with `max N` and `delay 3s`
  - `guard <bool_cel>`, `after step_a, step_b`, `retry 3 every 5s` / `no retry`
- **Gotchas:** Never name a step `in`, `err`, `item`, or `index`. Always pass single-object OpenRPC params as `req={...}`.

## `hview` Essentials
- **Structure:** `view <name> "Title"`, `use <service>.<domain>`, `use flow <flow_name> outputs {...}`, `query`, `state`, `let`, `action`, and component tree (`Row`, `Side`, `Pane`, `Column`, `Dashboard`, `StatCard`, `Card`, `FlowGraph`, `StepInspector`, `TraceView`, `RunProgress`, `Table`, `Code`).
- **Strict Type Rules (checked by `hero_app check`):**
  - OpenRPC enum fields (`CoordMode`, `CoordTier`) require literal enum values or typed ternary expressions — never pass an untyped `string` state variable directly into an enum field.
  - SmartID (`sid`) fields enforce minimum length 4: use `string(s.?sid.orValue("none"))` instead of `""`.
  - Always check apps with `hero_app check <app_dir>`.
