# What it is

**Reflex runs small programs that are made only of calls to your services, and it checks each one before it starts.** Such a program is called a *flow*. You write it yourself in the language hflow, or you ask in plain words and a model writes it for you.

An AI agent of today does a job in small steps: it reads, thinks, calls a tool, reads the answer, and thinks again. Every step costs money and time, your data goes through the model, and tomorrow it does the job in another way. You do not think about how to ride a bicycle each time. After a while it is a reflex.

![From a sentence to a run: a model takes part the first time, and after that it is not needed](svg/01_think_once.svg)

## What it is good for

- **A job that comes back.** Look every morning which jobs failed, and get the last lines of their logs.
- **A question over several services.** Take the companies from one and the deals from another, and put them side by side.
- **Work that must not half happen.** Order the steps, clean up when one fails, and see afterwards what was done.
- **An agent on a leash.** It may write a flow, but the flow is checked, and you can say that it may only read.

It is not a general programming language. A flow has no files, no network and no clock of its own: it only calls methods of services and works with what they answer. When a service has no method for something, the service needs one.

## Words used in this book

| Word | What it means |
|---|---|
| service, domain, method | A program, a part of it, and one thing it can do: `hero_proc.jobs.job_list_full` |
| flow | The document: inputs, steps and outputs. It is stored under a name |
| step | One line of it: a call, a calculation, or a choice |
| plan | What the compiler makes from a flow that is right. Only plans run |
| run | One time that a plan was carried out, with every step |
| hero_router | The program that knows all services and who may call them |

## Where it stands

Reflex is a service of Hero OS. This one, `hreflex`, is the Rust service `hero_reflex` written again in the language Blood: the same methods, the same types and the same stored rows. Since 30 December 2026 it does the real work on one of our own machines, in the place of the Rust one.

It is young. The version is 0.1.0 and `hero_repo.toml` says `construction`. The chapter [Blood and Rust](09_blood_and_rust.md) says what differs, and [When it does not work](10_when_it_does_not_work.md) says what was never tried.
