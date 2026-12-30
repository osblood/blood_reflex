# MCP Tool Set

hero_reflex's methods are reachable as tools through hero_router's MCP gateway at `/local/hero_reflex/mcp`. These are the ones an agent works with:

| Tool | Domain | Role |
|---|---|---|
| `compose_persona` | compose | Hand the whole request, asked as a persona, to hero_reflex and get a checked flow back, as hflow |
| `compose_ask` | compose | Hand a request over in plain words (no persona needed) and get its flow written, checked and run, and its `outcome` back, in one call; `allow_mutating`, `allow_services` and `allow_methods` fence what it may call |
| `compose_personas` | compose | The personas to ask as, with their services |
| `catalog_search` | research | Find methods for a request (hero_router `intent_match`) |
| `catalog_tree` | research | Browse node → service → domain → methods (hero_router `catalog`) |
| `catalog_describe` | research | Exact contracts, read from hero_router |
| `check_document` | check | Validate or compile a draft |
| `check_expression` | check | Check one CEL expression |
| `check_codes` | check | Diagnostic reference |
| `run_flow` | run | Check a stored flow and start it in one call |
| `run_start` | run | Start a plan |
| `run_inspect` | run | Graph and states |
| `run_events` | run | Incremental events |
| `run_payload` | run | Result pages |
| `run_cancel` | run | Cancel |
| `run_report` | run | The whole run as one markdown text: request, models, steps, results, why it failed |
| `run_visualize` | run | A succeeded run's output as a markdown/HTML page |
| `system_agent_guide` | system | This guide |

An agent acting without a person's approval passes `allow_mutating: false` to `compose_ask`, `run_flow` and `run_start`; hero_reflex then refuses any mutating or unknown-effect call (`MUTATING_NOT_ALLOWED`). `allow_services` and `allow_methods` keep the run inside the services and methods the agent may reach (`SERVICE_NOT_ALLOWED`). These only tighten: a fence can never widen what the caller already may do. Under any of them a flow may not call hero_reflex's own methods beyond `research` (compose, run, define, check, cache, ...): that call would come back without the limits. An agent that cuts its own tool calls off after a time passes `deadline_s` to `compose_ask` below that cutoff, so it gets the outcome (or `timeout` and the `run_sid`) instead of nothing.

The gateway is local-only, and that is fine: an agent talks to its local hero_reflex, and hero_reflex reaches every node.
