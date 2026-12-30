# Performance: Rust and Blood side by side

Measured 2026-12-30 by `integration_tests/e2e/performance/report.py`, which writes this page. Blood: blood_reflex 0.1.0 (commit not known), a release build.

## Requests per second

| Case | At once | Rust, published | Rust, glibc | Blood | Blood / published | Blood / glibc |
|---|--:|--:|--:|--:|--:|--:|
| ping | 1 | 1,974 (829 to 2,326) | 1,866 (717 to 2,444) | 1,876 (1,833 to 1,964) | 1.0× | 1.0× |
| ping | 32 | 4,092 (2,029 to 4,909) | 4,863 (2,707 to 5,411) | 4,843 (3,644 to 5,045) | 1.2× | 1.0× |
| read a flow of 60 steps | 8 | 777 (642 to 1,067) | 1,412 (1,365 to 1,483) | 1,543 (1,487 to 1,656) | 2.0× | 1.1× |
| list 100 of the flows | 8 | 144 (71 to 217) | 302 (271 to 345) | 672 (563 to 897) | 4.7× | 2.2× |
| events of a run of 50 rounds | 8 | 110 (100 to 129) | 201 (129 to 233) | 271 (213 to 295) | 2.5× | 1.3× |
| check a flow of 60 steps | 1 | 17 (12 to 30) | 31 (19 to 37) | 79 (34 to 86) | 4.6× | 2.6× |
| check a flow of 60 steps | 8 | 29 (16 to 44) | 81 (39 to 121) | 159 (100 to 247) | 5.5× | 2.0× |
| import a small flow | 8 | 175 (98 to 251) | 248 (199 to 375) | 629 (250 to 903) | 3.6× | 2.5× |
| write a log line | 8 | 2,194 (1,549 to 5,703) | 2,121 (1,028 to 5,510) | 3,009 (1,514 to 4,471) | 1.4× | 1.4× |
| find 50 log lines | 8 | 28 (21 to 46) | 44 (30 to 89) | 453 (310 to 605) | 16.3× | 10.3× |
| run: four sums | 1 | 12 (9 to 16) | 14 (12 to 14) | 18 (15 to 22) | 1.5× | 1.3× |
| run: four sums | 16 | 30 (23 to 43) | 36 (24 to 47) | 72 (59 to 96) | 2.4× | 2.0× |
| run: 20 calls in a row | 1 | 8 (5 to 8) | 8 (5 to 8) | 10 (7 to 12) | 1.4× | 1.4× |
| run: 20 calls in a row | 16 | 11 (11 to 11) | 11 (11 to 11) | 18 (17 to 18) | 1.6× | 1.6× |
| run: 50 rounds, 8 at a time | 1 | 2 (1 to 2) | 2 (1 to 3) | 8 (7 to 9) | 3.6× | 3.4× |
| run: 50 rounds, 8 at a time | 8 | 3 (0 to 3) | 1 (0 to 3) | 13 (9 to 17) | 4.9× | 9.8× |

The median of 4 runs each, with the lowest and highest. 415,054 answers were read; 0 were wrong or missing.

## Processor time and waiting time

| Case | At once | CPU ms: Rust, published | CPU ms: Rust, glibc | CPU ms: Blood | p50 / p99 ms: Rust, published | p50 / p99 ms: Rust, glibc | p50 / p99 ms: Blood |
|---|--:|--:|--:|--:|--:|--:|--:|
| ping | 1 | 0.07 | 0.06 | 0.07 | 0.5 / 0.9 | 0.5 / 1.6 | 0.5 / 1.1 |
| ping | 32 | 0.08 | 0.04 | 0.06 | 6.5 / 23.6 | 6.3 / 14.1 | 6.3 / 13.5 |
| read a flow of 60 steps | 8 | 2.45 | 1.05 | 0.19 | 9.8 / 22.7 | 5.2 / 12.4 | 4.8 / 11.7 |
| list 100 of the flows | 8 | 25.07 | 11.31 | 3.60 | 54.4 / 82.6 | 25.1 / 51.9 | 11.5 / 27.1 |
| events of a run of 50 rounds | 8 | 19.34 | 7.48 | 1.06 | 70.7 / 123.3 | 37.5 / 80.0 | 28.4 / 55.4 |
| check a flow of 60 steps | 1 | 56.86 | 26.13 | 7.20 | 50.4 / 152.6 | 32.6 / 51.6 | 11.9 / 23.7 |
| check a flow of 60 steps | 8 | 108.23 | 35.22 | 13.39 | 320.4 / 484.2 | 107.4 / 174.1 | 54.5 / 92.8 |
| import a small flow | 8 | 17.93 | 10.94 | 3.93 | 53.5 / 80.0 | 30.4 / 66.4 | 14.6 / 33.2 |
| write a log line | 8 | 0.13 | 0.12 | 0.12 | 2.8 / 16.5 | 2.9 / 16.8 | 2.5 / 13.6 |
| find 50 log lines | 8 | 45.57 | 27.36 | 2.31 | 297.9 / 517.2 | 185.1 / 365.3 | 18.7 / 36.1 |
| run: four sums | 1 | 33.49 | 30.22 | 18.75 | 67.9 / 160.9 | 65.0 / 154.6 | 45.1 / 182.0 |
| run: four sums | 16 | 34.78 | 28.37 | 15.52 | 549.7 / 752.5 | 460.4 / 609.2 | 220.0 / 379.8 |
| run: 20 calls in a row | 1 | 67.45 | 61.80 | 32.39 | 120.6 / 210.4 | 121.9 / 211.2 | 106.5 / 165.6 |
| run: 20 calls in a row | 16 | 102.22 | 83.77 | 36.64 | 1,287.0 / 1,502.2 | 1,277.2 / 1,433.4 | 849.9 / 972.0 |
| run: 50 rounds, 8 at a time | 1 | 314.39 | 271.22 | 66.69 | 441.1 / 502.8 | 411.0 / 468.2 | 120.3 / 315.2 |
| run: 50 rounds, 8 at a time | 8 | 487.50 | 208.39 | 75.34 | 2,000.0 / 2,000.0 | 1,000.0 / 1,000.0 | 646.7 / 816.9 |

CPU is that of the service itself, per request, without the router and hero_proc.

## Memory, disk and start

| | Rust, published | Rust, glibc | Blood |
|---|--:|--:|--:|
| Size of the program, MB | 107 | 110 | 23 |
| From start to the first answer, ms | 1,267 | 1,230 | 1,228 |
| Memory after the start, MB | 11.0 | 20.9 | 11.2 |
| Memory with the flows stored, MB | 27.7 | 96.1 | 47.4 |
| Memory after the load, MB | 98.9 | 526.2 | 164.6 |
| The same with the pages of the program, MB | 163.9 | 591.1 | 188.4 |
| Highest, with the pages of the program, MB | 198.9 | 633.4 | 188.4 |
| CPU at rest, % | 33.8 | 0 | 0 |
| Threads | 17 | 15 | 142 |
| Disk after the load, MB | 51.4 | 50.9 | 152.6 |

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
