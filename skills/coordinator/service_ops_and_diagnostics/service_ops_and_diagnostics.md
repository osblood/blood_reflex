# Service Ops & Diagnostics Orchestration

When diagnosing Hero services, failed jobs, or node health:

## Service Selection
- **`hero_proc`**: Service lifecycle, running/failed jobs, and schedules.
- **`hero_logger`**: High-throughput structured logs, alerts, watchdogs, and event silences.
- **`hero_router`**: Live route table, remote Mycelium peers, and AI model aliases (`aimodels`).
- **`hero_reflex`**: System status (`system.system_status`), stored flows (`define.flow_list_full`), active runs (`run`), and live catalog (`research.catalog_tree`).

## Tips & Tricks
1. **Inspect before mutating**: Always run status + log inspection in Wave 0 (read-only) before proposing restarts or cleanup in Wave 1.
2. **Use `adaptive_waves` for root-cause diagnosis**: When the fix depends on reading free-text error logs from `hero_proc` or `hero_logger`, set `needs_llm_gate = true` on the log-fetching task so the coordinator inspects the errors before choosing a remediation flow.
3. **Never blindly retry mutating ops**: If a restart or job trigger already succeeded (`changed = true`), do not re-trigger it on a downstream formatting error.
