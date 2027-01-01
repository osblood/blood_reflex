# How it works

**One app with one socket. The compiler makes a plan from a flow, and one task carries out each run.**

<!-- mdbooklet:image width="100%" align="center" caption="Internal architecture of Blood Reflex: callers enter through hero_router to hreflex's single binary socket, backed by SQLite, the live catalog, and downstream Hero services." -->
![The parts of Blood Reflex](svg/02_inside.svg)

This is what you find in it. The screens are the app `reflex` in the Navigator, which is inside `hreflex` (`services/hero_reflex/happs2/reflex`):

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

## From text to plan

The compiler reads the flow, asks the router for the contract of every method that it names, works out the type of each value, and finds out which step needs which. What comes out is a plan. It never changes, and it is signed with a key of this machine, so nobody can slip in a plan that the compiler did not make.

`check_document` with `store: false` does all of this and keeps nothing. That is what the editor does while you type.

## From plan to run

One task drives a run and holds all that it knows. Only the calls are tasks of their own. As soon as a step has all that it needs, it starts. Connections and sessions are shared by all runs.

What a call is going to do is written to the disk **before** it is sent. That is slower than keeping it in memory. It is also the reason that Reflex knows after a crash what may have happened.

## After a crash

<!-- mdbooklet:image width="100%" align="center" caption="Crash recovery decision tree: Blood Reflex resumes automatically only when open calls were answered or are explicitly safe to repeat." -->
![What happens to a run after a crash](svg/03_after_a_crash.svg)

We killed it five times with `kill -9`, while eight callers stored flows and eight started runs. Of 1,150 flows that it had answered for, none was lost, and it answered again after 1.2 seconds ([stability.md](https://forge.ourworld.tf/blood_code/blood_reflex/src/branch/development/docs/stability.md)).

## Who may do what

- `hero_router` knows who calls. It decides whether that person, agent or other Hero may call a method of Reflex at all. Reflex asks it who is behind each call.
- **Starting and scheduling** a flow, and switching a schedule on, is only for this Hero itself and its administrators. So is deleting a run, changing limits and settings, and the reset.
- A schedule can be changed by who made it, and by an administrator.
- Reading and stopping runs, and storing flows, has no rule of its own in Reflex: there the rights in the router decide.
- Rows of runs and plans cannot be written from outside by anybody else.
- A caller that limits a run ([It may only read](06_ask_in_plain_words.md)) gets that limit checked twice: by the compiler, and again when a plan starts.

When a run is for a person, its calls on this Hero go out in the name of that person. Without one they go out as this Hero itself. What it reads is stored with the run for a day, so who may read runs can read those values too.
