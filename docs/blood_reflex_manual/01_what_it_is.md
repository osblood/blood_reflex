# What Blood Reflex Is

**Reflex does a job that comes back, in the same way each time, by calling your services.** You write the steps once, or you say in plain words what you want and an AI model writes them. Such a list of steps is called a *flow*, and it is checked before it starts. The app is called `hreflex`.

> **Part of Hero OS.** [Hero OS](https://bloodos.twin.tf/hero-os/) is all our apps together: one place to work for people and agents, on a machine that is yours. `hreflex` is one of them.

## Why we made it

Every Monday you want to know who did not pay. An AI agent of today does that in small steps: it reads, thinks, calls a tool, reads the answer, and thinks again. Every step costs money and time, your data goes through the model, and next Monday it does the job in another way.

You do not think about how to ride a bicycle each time. After a while it is a reflex. So here the model thinks once. What comes out is a small program that you can read, and from then on a machine runs it without a model.

<!-- mdbooklet:image width="100%" align="center" caption="From a sentence to a run: a model drafts the flow once, the compiler checks it, and every later run skips the model." -->
![From a sentence to a run](svg/01_think_once.svg)

## What it does

- **A job that comes back.** Look every morning which jobs failed, and fetch the last lines of their logs.
- **A question across several services.** Take companies from one service and deals from another, and put them side by side.
- **Work that must not half happen.** Put the steps in order, clean up when one fails, and see afterwards what ran.
- **An agent on a leash.** A model may write a flow, and the compiler decides whether it may run. You can say that it may only read.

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

<!-- mdbooklet:image width="100%" align="center" caption="The editor in the Navigator, with a flow and the answer of the compiler" -->
![A flow in the editor of Reflex](img/03_editor_check.png)

## How it fits together

<!-- mdbooklet:image width="100%" align="center" caption="Write, check and run are in one app. The work itself is done by your services" -->
![Who uses Reflex, its three parts, what it calls, and where its data is](svg/parts.svg)

1. You, a script or an agent give Reflex a flow, or a question in plain words. For a question it asks a model, through `hero_router`, the router of your Hero.
2. The compiler asks the router what each method takes and gives, and checks every step against that. When something is wrong, it says where and how to repair it.
3. A flow that is good becomes a plan. It is signed, so nobody can slip in another one.
4. A run does the steps of the plan. What does not need each other goes at the same time. What a call will do is on the disk before it is sent.
5. Flows, plans, runs and schedules are in one SQLite file on your machine.

More in [How it works](08_how_it_works.md).

## What makes it different

- **The model is not there when it runs.** So a run costs nothing for a model, unless a step of your own asks one. And it goes the same way each time.
- **The mistake comes before the start.** A method that does not exist, a value that may be missing, a call that may not be made: the compiler refuses the flow, and not the customer on a Tuesday in March.
- **"It may only read" is checked by a program.** It is not a request to a model. It is as good as the descriptions of your services are: see [It may only read](06_ask_in_plain_words.md#it-may-only-read).
- **After a crash it knows what may have happened.** It goes on only where that is safe. Else the run says *unknown*, and a person looks.
- **You do not say what can go side by side.** It follows from which step needs which.

An agent does other things better: a job that is new each time, or that needs a judgement at every step. And when you want to work with files or other websites, use a script.

## How far it is

- **It works:** since 30 December 2026 it does the real work on one of our machines, in the place of the Rust service `hero_reflex`. It has the same methods and the same stored rows. That is not long.
- **Under load:** in 16 minutes of mixed load it finished 6,745 runs, and the best Rust build 1,414, each in a small Hero of its own on one busy machine. It wrote more to the disk: 463 MB against 97. The Rust builds are made small, not fast. [All numbers](09_blood_and_rust.md).
- **Killed on purpose:** five times with `kill -9`, while eight callers stored flows. Of 1,150 flows that it had said yes to, none was lost.
- **Never tried:** finding an old flow that *means* the same as a new question, with a real model for it. And going back to the Rust service.

[When it does not work](10_when_it_does_not_work.md) has the known limits.

## Where to go

| You want to | Read |
|---|---|
| make and run a first flow, and know the words | [Quick start](02_start.md) |
| write one yourself | [Write a flow](03_write_a_flow.md), [When the compiler says no](04_when_the_compiler_says_no.md) |
| run it each morning, and see what it did | [Run and follow](05_run_and_follow.md) |
| let a model write it | [Ask in plain words](06_ask_in_plain_words.md) |
| look up a command or a method | [Reference](07_reference.md), [Schemas](11_schemas.md) |
| know how it is made | [How it works](08_how_it_works.md) |
| come from the Rust one | [Blood and Rust](09_blood_and_rust.md) |
| repair something | [When it does not work](10_when_it_does_not_work.md) |
