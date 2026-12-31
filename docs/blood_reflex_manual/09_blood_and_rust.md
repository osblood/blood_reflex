# Blood and Rust

**It has the same methods, types and stored rows as the Rust service `hero_reflex`, so that callers cannot tell them apart.** Scripts in `compatibility_test/` send the same calls to both and compare the answers.

## Take the place of the Rust one

```bash
compatibility_test/takeover.py      # first: the same, on a copy of all live files
make take-over                      # stops hero_reflex, keeps its program and a copy of the rows, and starts this one under that name
make give-back                      # the way back
```

`make take-over` was done on one of our machines on 30 December 2026, and it has worked there since. **`make give-back` was never tried.** What installs `hero_reflex` again, such as `lab build hero_reflex --restart`, brings the Rust program back too.

One thing does not come along: the rules for events (triggers and watchdogs). The Rust service has those in another file. Write them again.

## What differs

- There is no `rpc.sock`. A program that spoke HTTP to that socket has to go through the router.
- At most 96 runs go on at once, also when the limit of 64 is raised above that. The others wait.
- A `plan.key` that cannot be read stops the start. The Rust service writes a new one, and all stored plans are void.
- After a stop, a call that still waited for its turn is not sent. The Rust service sends it.
- Some error texts are shorter. Their code and place are the same.
- Do not run both on the same files: the ids of runs come from one file.

The [README](https://forge.ourworld.tf/blood_code/blood_reflex) has the full list.

## What was measured

```chart
type  = "bar"
title = "Runs finished in 16 minutes of mixed load (higher is better)"
x     = ["Rust (published)", "Rust (glibc)", "Blood"]

[[series]]
name = "Completed runs"
data = [1136, 1414, 6745]
```

```chart
type  = "bar"
title = "Processor time for 50 rounds, ms (lower is better)"
x     = ["Rust (published)", "Rust (glibc)", "Blood"]

[[series]]
name = "CPU time (ms)"
data = [314, 271, 67]
```

| Measured on 30 December 2026 | Rust, published | Rust, glibc | Blood |
|---|--:|--:|--:|
| Runs finished in 16 minutes of mixed load | 1,136 | 1,414 | 6,745 |
| Requests answered in that time | 256,223 | 396,533 | 565,974 |
| Wrong or missing answers | 4 | 0 | 0 |
| Memory at the end, MB | 181 | 2,100 | 316 |
| Disk at the end, MB | 81 | 97 | 463 |
| Check a flow of 60 steps, processor ms | 57 | 26 | 7 |
| 50 rounds in one run, processor ms | 314 | 271 | 67 |
| Ping, 32 at once, per second | 4,092 | 4,863 | 4,843 |
| Size of the program, MB | 107 | 110 | 23 |

"Published" is the build of our build farm with the C library musl, "glibc" the same source built for this machine. All three ran at the same time or in turns, each in a small Hero of its own.

Read it with care:

- **The Rust builds are made small, not fast** (`opt-level = "z"`). A first measurement with `opt-level = 3`, on a very busy machine, brought Rust closer: for the flow of 60 steps 17 ms against 13 for Blood.
- **Blood used more disk**, mostly because it did more runs. For each finished run it was 66 KB, against 56 to 59.
- **Memory grows under load**: in Blood from 138 to 316 MB in the 16 minutes. It has many threads, 142 after the test for speed, against 15 to 17.
- **With 128 callers at once** Blood gave 642 answers per second to a ping, and Rust 3,028 to 5,283. It did not come back when both were measured in turns: then they were equal. We do not know why.
- The machine was never quiet. Trust the processor time more than the answers per second.

All numbers, and how they were made: [performance.md](https://forge.ourworld.tf/blood_code/blood_reflex/src/branch/development/docs/performance.md) and [stability.md](https://forge.ourworld.tf/blood_code/blood_reflex/src/branch/development/docs/stability.md).
