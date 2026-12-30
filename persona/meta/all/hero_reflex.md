## hero_reflex

Turn a plain-language task into a checked, runnable flow that calls services across your nodes. Browse every available capability, write and edit flows, validate and repair them, run them step by step and show their output as a page, inspect runs, their events, logs and outputs, rerun them, and see what composing a flow cost in model calls.

- research
  - discover what services, domains and methods are available across your nodes, and read a method's exact contract
  - search capabilities for a plain-language request, and see how methods relate and are called in order
- define
  - write, import, export, clone, rename, delete and version flow documents, and edit their steps
  - convert flows between formats, see which flows use a flow, and turn a sub-flow into a stored flow
- check
  - validate a stored flow or a draft and turn it into a frozen, runnable plan
  - type-check an expression, check that one value fits another, list diagnostic codes and auto-repair a draft
- run
  - start, check-and-start, cancel, rerun and delete runs of flows (waiting for another service is done inside a flow, not with this)
  - list and inspect runs, read events, payloads and logs for each run and step
  - show a finished run's output as a readable page
- compose
  - turn a plain-language request, asked as a persona, into a checked flow, and optionally store it, run it, judge the outcome against what was expected, correct it and show the output as a page
  - list personas, verify a flow against an expected outcome, follow the live trace of a request, and report the model calls, tokens and cost
- intent_gen
  - generate, check and preview the purpose sentences that describe every service domain, as background runs with progress and logs
  - measure how well those sentences find their own method, and refresh their search index
- schedule
  - run stored flows on a cron or interval timer, create, enable, disable or remove schedules, and see when each fires next
