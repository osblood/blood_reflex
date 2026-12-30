# Coordinator Planning Patterns

Use these rules whenever planning a multi-step Hero Reflex flow:

## 1. Strategy Selection
- **`direct`**: Use ONLY when the prompt maps cleanly to a single service/domain or one existing `CheckedFlow`.
- **`static_dag`** *(default preference)*: Use whenever every substep and its data wiring (`from_task.from_output -> input`) is known upfront. Independent Wave 0 subflows run in parallel automatically inside `hero_reflex_executor`.
- **`adaptive_waves` / `hybrid`**: Use ONLY when downstream steps require semantically interpreting unstructured live output (e.g. error logs or free-text research reports) before choosing the next action.

## 2. Subflow Granularity Tips
- **Every subflow MUST call at least one service RPC**: `compose_ask` rejects any flow that calls zero services. NEVER create a standalone "summarize / assemble Markdown outline / combine results without calling a service" task — keep tasks focused on real service RPCs and let the top-level flow outputs and Coordinator synthesis combine them.
- Keep each leaf task scoped to **1–2 domains** so `compose_ask` hits the Ask Cache or compiles on the first pass.
- Give each task explicit `expected_outputs` names and `target_services` so the top-level stitcher wires `step.field` cleanly.
- Never use reserved `.hflow` identifiers (`in`, `err`, `item`, `index`) as `task.id`.

## 3. Safety & Fences
- When `mutating_allowed: false`, NEVER emit a task with `mutating = true` or a destructive prompt (delete, terminate, clear, restart).
- Separate read-only discovery tasks (Wave 0) from mutating action tasks (Wave 1+) so read-only data can be verified before any side effect occurs.
