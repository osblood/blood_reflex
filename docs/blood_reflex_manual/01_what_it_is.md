# What Blood Reflex Is

**Reflex runs small programs made only of calls to your Hero services, and checks each one before it starts.** Such a program is called a *flow*. You write it yourself in `hflow`, or you ask in plain words and a model drafts it once.

> **Part of Hero OS.** [Hero OS](https://bloodos.twin.tf/hero-os/) is all our apps together: one place to work for people and agents, on a machine that is yours. `hreflex` is one of them.

An AI agent of today does a job in small steps: it reads, thinks, calls a tool, reads the answer, and thinks again. Every step costs money and time, your data goes through the model, and tomorrow it does the job in another way. You do not think about how to ride a bicycle each time. After a while it is a reflex.

<!-- mdbooklet:image width="100%" align="center" caption="From a sentence to a run: a model drafts the flow once, the compiler checks it, and every later run skips the model." -->
![From a sentence to a run](svg/01_think_once.svg)

## What it is good for

- **A job that comes back.** Check every morning which jobs failed, and fetch the last lines of their logs.
- **A question across several services.** Pull companies from one service and deals from another, and put them side by side.
- **Work that must not half happen.** Order the steps, clean up when one fails, and inspect afterwards what ran.
- **An agent on a leash.** A model may write a flow, but the compiler enforces schemas, optional guards, and read-only limits before anything executes.

It is not a general programming language. A flow has no files, no network, and no clock of its own: it only calls methods of Hero services and works with what they answer. When a service lacks a method, add it to the service.

## Workspaces at a glance

Reflex ships an embedded Hero Navigator app (`services/hero_reflex/happs2/reflex`) alongside its binary RPC API:

```mindmap
# Blood Reflex
- Authoring
  - Ask (plain words to flow)
  - Coordinator (multi-flow planner)
  - Split Editor (hflow, jsflow, pyflow, OTOML)
- Validation
  - Live type & contract compiler
  - Optional-value guards & autofix
  - Read-only & sealed safety fences
- Execution
  - Saved Flows library
  - Live Run Inspector & step events
  - UTC Cron & interval Schedules
- Discovery
  - Live Service Catalog (hero_router)
  - Service & domain Map
  - AI Profiles & Skills
```

## Words used in this book

| Word | What it means |
|---|---|
| service, domain, method | An app, a part of it, and one thing it can do: `hero_proc.jobs.job_list_full` |
| flow | The document: inputs, steps, and outputs, stored under a name |
| step | One line of a flow: a service call, calculation, branch, loop, or fan-out |
| plan | The signed, immutable execution plan the compiler builds from a valid flow |
| run | One execution of a plan, with per-step timing, events, and outputs |
| hero_router | The router that discovers all services, checks permissions, and bridges JSON-RPC |

## Where it stands

Reflex is a core service of Hero OS. This implementation, `hreflex`, rewrites the Rust `hero_reflex` service in Blood with the same schemas, method IDs, and SQLite tables so callers and Hero Navigator apps work identically. See [Blood and Rust](09_blood_and_rust.md) for compatibility details and [Troubleshooting](10_when_it_does_not_work.md) for known limits.
