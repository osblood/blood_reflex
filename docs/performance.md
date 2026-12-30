# Performance: Rust and Blood side by side

Measured 2026-12-30 by `integration_tests/e2e/performance/report.py`, which writes this page. Blood: blood_reflex 0.1.0 (commit not known), a release build.

## Requests per second

| Case | At once | Rust, published | Rust, glibc | Blood | Blood / published | Blood / glibc |
|---|--:|--:|--:|--:|--:|--:|
| ping | 1 | 2,442 (1,301 to 2,545) | 2,580 (1,846 to 2,655) | 2,148 (1,044 to 2,404) | 0.9× | 0.8× |
| ping | 32 | 5,466 (3,440 to 5,805) | 5,703 (5,618 to 5,897) | 5,070 (4,500 to 5,586) | 0.9× | 0.9× |
| read a flow of 60 steps | 8 | 955 (581 to 988) | 1,549 (777 to 1,631) | 1,492 (1,061 to 1,817) | 1.6× | 1.0× |
| list 100 of the flows | 8 | 186 (129 to 232) | 350 (346 to 360) | 624 (348 to 980) | 3.4× | 1.8× |
| events of a run of 50 rounds | 8 | 134 (124 to 151) | 265 (239 to 269) | 312 (282 to 315) | 2.3× | 1.2× |
| check a flow of 60 steps | 1 | 25 (19 to 29) | 36 (21 to 38) | 61 (39 to 89) | 2.4× | 1.7× |
| check a flow of 60 steps | 8 | 38 (30 to 46) | 115 (104 to 124) | 245 (223 to 257) | 6.4× | 2.1× |
| import a small flow | 8 | 238 (173 to 259) | 375 (365 to 379) | 1,094 (893 to 1,120) | 4.6× | 2.9× |
| write a log line | 8 | 5,773 (5,354 to 5,813) | 5,634 (5,091 to 5,862) | 5,664 (4,448 to 5,712) | 1.0× | 1.0× |
| find 50 log lines | 8 | 39 (23 to 52) | 51 (34 to 72) | 632 (610 to 643) | 16.2× | 12.4× |
| run: four sums | 1 | 20 (17 to 20) | 19 (19 to 21) | 24 (23 to 26) | 1.2× | 1.2× |
| run: four sums | 16 | 41 (36 to 46) | 44 (35 to 48) | 94 (78 to 105) | 2.3× | 2.1× |
| run: 20 calls in a row | 1 | 8 (7 to 8) | 8 (7 to 9) | 12 (10 to 12) | 1.5× | 1.4× |
| run: 20 calls in a row | 16 | 10 (6 to 11) | 11 (5 to 11) | 18 (13 to 22) | 1.9× | 1.7× |
| run: 50 rounds, 8 at a time | 1 | 2 (2 to 3) | 2 (2 to 3) | 8 (7 to 10) | 4.2× | 4.2× |
| run: 50 rounds, 8 at a time | 8 | 3 (1 to 3) | 3 (2 to 3) | 16 (15 to 17) | 5.5× | 5.5× |

The median of 4 runs each, with the lowest and highest. 573,393 answers were read; 0 were wrong or missing.

## Processor time and waiting time

| Case | At once | CPU ms: Rust, published | CPU ms: Rust, glibc | CPU ms: Blood | p50 / p99 ms: Rust, published | p50 / p99 ms: Rust, glibc | p50 / p99 ms: Blood |
|---|--:|--:|--:|--:|--:|--:|--:|
| ping | 1 | 0.05 | 0.04 | 0.06 | 0.4 / 0.7 | 0.4 / 0.5 | 0.4 / 0.9 |
| ping | 32 | 0.04 | 0.03 | 0.05 | 5.7 / 10.5 | 5.5 / 9.7 | 6.0 / 14.3 |
| read a flow of 60 steps | 8 | 2.46 | 0.97 | 0.20 | 7.8 / 19.0 | 4.8 / 10.4 | 5.3 / 10.8 |
| list 100 of the flows | 8 | 20.73 | 10.32 | 6.70 | 43.2 / 57.7 | 21.7 / 43.5 | 15.7 / 25.1 |
| events of a run of 50 rounds | 8 | 19.69 | 6.47 | 0.95 | 56.8 / 109.3 | 29.0 / 53.7 | 25.3 / 42.3 |
| check a flow of 60 steps | 1 | 38.62 | 22.31 | 10.04 | 34.9 / 74.9 | 26.3 / 41.1 | 17.5 / 33.4 |
| check a flow of 60 steps | 8 | 98.53 | 32.14 | 12.13 | 203.7 / 291.9 | 67.6 / 107.2 | 32.4 / 45.3 |
| import a small flow | 8 | 16.09 | 9.89 | 3.36 | 33.0 / 50.6 | 20.2 / 45.2 | 7.2 / 12.7 |
| write a log line | 8 | 0.06 | 0.06 | 0.08 | 1.4 / 2.1 | 1.4 / 2.1 | 1.4 / 2.3 |
| find 50 log lines | 8 | 46.84 | 29.79 | 1.69 | 216.7 / 390.1 | 155.0 / 328.5 | 12.6 / 14.0 |
| run: four sums | 1 | 19.54 | 19.01 | 11.34 | 40.4 / 102.8 | 39.4 / 128.0 | 36.1 / 129.8 |
| run: four sums | 16 | 27.46 | 25.59 | 12.77 | 373.2 / 549.9 | 348.2 / 588.2 | 164.1 / 280.1 |
| run: 20 calls in a row | 1 | 68.18 | 63.21 | 28.56 | 120.3 / 193.7 | 119.1 / 183.4 | 98.9 / 156.5 |
| run: 20 calls in a row | 16 | 121.74 | 97.63 | 40.47 | 1,470.4 / 1,664.2 | 1,464.7 / 1,599.2 | 834.1 / 957.3 |
| run: 50 rounds, 8 at a time | 1 | 339.06 | 301.22 | 62.34 | 473.8 / 574.3 | 483.8 / 556.8 | 126.2 / 252.6 |
| run: 50 rounds, 8 at a time | 8 | 518.57 | 405.54 | 64.99 | 2,000.0 / 2,000.0 | 2,000.0 / 2,000.0 | 507.3 / 654.0 |

CPU is that of the service itself, per request, without the router and hero_proc.

## Memory, disk and start

| | Rust, published | Rust, glibc | Blood |
|---|--:|--:|--:|
| Size of the program, MB | 107 | 110 | 22 |
| From start to the first answer, ms | 1,249 | 1,226 | 1,229 |
| Memory after the start, MB | 11.0 | 21.0 | 11.3 |
| Memory with the flows stored, MB | 28.0 | 108.8 | 48.5 |
| Memory after the load, MB | 117.5 | 564.8 | 179.7 |
| The same with the pages of the program, MB | 182.4 | 632.4 | 202.7 |
| Highest, with the pages of the program, MB | 224.8 | 660.6 | 203.3 |
| CPU at rest, % | 24.4 | 0.2 | 0 |
| Threads | 16 | 16 | 73 |
| Disk after the load, MB | 53.2 | 55.4 | 187.0 |

## How to read this

- **Three boxes that differ in one program.** Each has its own hero_proc and hero_router, the same ones, on an empty disk. The service has 4 processors (two whole cores), the router 4 others, the load 2, hero_proc 2. All calls go through the router, as in real use.
- **In turns**: A B C C B A, then C B A A B C. This machine is never quiet, so trust the CPU time more than the requests per second.
- **The disk counts.** The boxes wait for the real disk, and one such wait takes 10 to 20 ms here. That is most of the time of a small run, in Rust and in Blood.
- **Both Rust builds are made small, not fast**: `opt-level = "z"` in the `Cargo.toml` of hero_reflex. With `opt-level = 3` Rust would use less CPU than here; how much was not measured. "Published" is the musl build of the build farm, "glibc" the same commit built for this machine. musl keeps less memory, and its allocator is slow with many threads.
- **Not the `hero_reflex` in `~/hero/bin` of 30 December 2026:** that is a debug build, many times slower than both.
- **Memory** is what only this process has and no file can give back. In Blood it grows under load to a few MB for each thread of its pool: the SQLite library reads the whole schema again when the file has grown, and each thread keeps the blocks that it freed.
- Models and vectors are not in this test: they wait for other services.
- **The services do not hold the same amount at the end.** Each case takes a fixed time, so the faster one stores more: in the measurement of 30 December 2026 Blood did 2,049 runs and 12,608 imports, Rust (glibc) 1,009 and 4,485. A part of its disk and memory after the load comes from that. How much it takes for each run was not measured apart.
- **Log lines:** Rust gets slower as the log grows (from about 70 to 35 requests per second between the two rounds), Blood gives the newest lines from memory. So the factor there depends on how long the service has run.
- **2,000 ms is the highest p50 and p99 that the load program can show.** Fifty rounds with 8 at once took up to 3.4 seconds in Rust.
- **"CPU at rest" of the published Rust build** was 24% half a minute after the load, and 0% before it. Seen in one measurement; not looked into.
