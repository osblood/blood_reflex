# Speed: three builds of the Rust service, and Blood

Measured on 30 December 2026, from 17:44 to 17:48, with `compatibility_test/speed.py now=PROGRAM native=PROGRAM native_o3=PROGRAM`. All are release builds. **The machine was very busy:** a load of 105 when it began and 66 when it ended, on 16 processors. Read these numbers as rough.

| Name | What | Commit |
|---|---|---|
| Rust now | `opt-level = "z"`, as in its `Cargo.toml` | 2df926bc87 |
| Rust native | the same with `-C target-cpu=native` | b931f025bd |
| Rust native + 3 | `-C target-cpu=native` and `opt-level = 3` | b931f025bd |
| Blood | `blood build` | 1fafcbf9db |

"Rust now" is some hours older than the other two Rust builds. `opt-level = 3` without `native` was not measured.

## Processor time for one answer, in ms

| What | At once | Rust now | Rust native | Rust native + 3 | Blood |
|---|--:|--:|--:|--:|--:|
| ping, one caller | 1 | 5.54 | 0.39 | 0.28 | 0.50 |
| ping | 32 | 0.11 | 0.12 | 0.09 | 0.14 |
| read a flow of 60 steps | 8 | 1.73 | 1.61 | 0.74 | 0.64 |
| list 100 flows | 8 | 8.71 | 7.00 | 2.44 | 1.54 |
| check a flow of 60 steps | 8 | 35.98 | 36.08 | 17.17 | 12.98 |
| store a small flow | 8 | 7.21 | 6.73 | 2.67 | 2.18 |
| write a log line | 8 | 0.18 | 1.78 | 0.13 | 0.23 |
| find 50 log lines | 8 | 3.19 | 1.87 | 2.31 | 4.96 |
| run: four sums | 8 | 30.97 | 23.14 | 14.91 | 12.59 |
| run: 20 calls in a row | 8 | 96.04 | 121.25 | 76.67 | 38.27 |
| run: 50 rounds, 8 at a time | 2 | 354.17 | 322.50 | 230.00 | 69.65 |

It is the time of the service itself, without the router and hero_proc. The 5.54 and the 1.78 do not fit the rest: with two turns of a second each, on this machine, one bad moment is enough for that.

## Answers per second

| What | At once | Rust now | Rust native | Rust native + 3 | Blood |
|---|--:|--:|--:|--:|--:|
| ping, one caller | 1 | 93 | 182 | 178 | 208 |
| ping | 32 | 759 | 594 | 734 | 574 |
| read a flow of 60 steps | 8 | 136 | 149 | 172 | 156 |
| list 100 flows | 8 | 66 | 70 | 131 | 170 |
| check a flow of 60 steps | 8 | 18 | 20 | 27 | 28 |
| store a small flow | 8 | 108 | 114 | 216 | 188 |
| write a log line | 8 | 794 | 436 | 826 | 657 |
| find 50 log lines | 8 | 198 | 318 | 303 | 160 |
| run: four sums | 8 | 38 | 41 | 54 | 68 |
| run: 20 calls in a row | 8 | 12 | 8 | 8 | 21 |
| run: 50 rounds, 8 at a time | 2 | 3 | 4 | 5 | 19 |

These say more about the machine than about the programs: on the same day, with less other work, the same ping gave about 6,000 per second for both (see [speed.md](speed.md)).

## Memory and size

| | Rust now | Rust native | Rust native + 3 | Blood |
|---|--:|--:|--:|--:|
| Highest memory, MB | 288 | 334 | 274 | 92 |
| Program, MB | 110 | 109 | 88 | 23 |
| Wrong answers | 0 | 0 | 0 | 0 |
