# Stability: Rust and Blood under a long load

Measured 2026-12-30 by `integration_tests/e2e/stability/report.py`, which writes this page. All three are release builds, each in a Hero of its own, and they work at the same time on the same processors.

## 16 minutes of everything at once

24 callers without a pause: three kinds of runs, reading, checking and storing flows, the log.

|  | Rust, published | Rust, glibc | Blood |
|---|--:|--:|--:|
| Requests answered | 256,223 | 396,533 | 565,974 |
| Wrong or missing answers | 4 | 0 | 0 |
| Runs finished | 1,136 | 1,414 | 6,745 |
| Processor seconds used | 1,270 | 1,250 | 1,114 |
| Memory after the first round, MB | 86.3 | 318.7 | 137.8 |
| Memory after the last round, MB | 181.2 | 2099.8 | 316.0 |
| Highest memory of a round, MB | 182.6 | 2099.8 | 340.0 |
| Memory, last quarter against the one before, MB | +21.4 | +610.9 | +49.3 |
| Open files, first and last round | 171 / 776 | 198 / 796 | 128 / 144 |
| Threads, first and last round | 49 / 60 | 66 / 80 | 84 / 94 |
| Disk at the end, MB | 81.3 | 97.1 | 462.9 |
| Disk per finished run, KB, with all that was stored beside it | 58.8 | 56.2 | 65.9 |

### Is it as fast at the end as at the beginning?

Per second: the median of the first five rounds → that of the last five.

| Work | Rust, published | Rust, glibc | Blood |
|---|--:|--:|--:|
| check | 2.8 → 1.9 | 7.8 → 3.9 | 10.1 → 4.5 |
| events | 10.2 → 9.2 | 22.6 → 17.1 | 55.4 → 46.6 |
| flow_get | 33.8 → 31.1 | 58 → 48.7 | 127.7 → 108.4 |
| import | 10.8 → 5.2 | 19.9 → 6.5 | 43.5 → 14.8 |
| list | 10.3 → 4.3 | 20 → 6.4 | 45.4 → 9.8 |
| log_find | 6.9 → 0.7 | 15.4 → 1.7 | 26 → 18.3 |
| log_insert | 125.5 → 121.3 | 190.3 → 198.8 | 262.8 → 246.6 |
| ping | 127.9 → 124.8 | 196 → 213.7 | 266.6 → 256.4 |
| run_calls | 0.1 → 0.1 | 0.2 → 0.1 | 0.8 → 0.2 |
| run_each | 0.2 → 0.1 | 0.3 → 0.1 | 1.4 → 0.5 |
| run_math | 1.4 → 0.9 | 2 → 0.9 | 9.6 → 4.2 |

The slowest 1% took longer than, in ms (median of all rounds):

| Work | Rust, published | Rust, glibc | Blood |
|---|--:|--:|--:|
| check | 1,363 | 912 | 814 |
| events | 487 | 298 | 161 |
| flow_get | 248 | 180 | 94 |
| import | 657 | 611 | 233 |
| list | 734 | 593 | 294 |
| log_find | 1,333 | 670 | 165 |
| log_insert | 127 | 70 | 63 |
| ping | 124 | 71 | 62 |
| run_calls | 2,000 or more | 2,000 or more | 2,000 or more |
| run_each | 2,000 or more | 2,000 or more | 2,000 or more |
| run_math | 2,000 or more | 2,000 or more | 1,559 |

Wrong answers of Rust, published: `wrong answer: {"id":2,"jsonrpc":"2.0","result":{"acts_for":"","box_fallback":false,"cancel_requested":false,"counts":{"cancelled":0,"failed":0,"pending":0,"ready":0,"running":0,"skipped":0,"succeeded"`

## Killed in the middle of work

`kill -9` while eight callers store flows and eight start runs, then a new start.

|  | Rust, published | Rust, glibc | Blood |
|---|--:|--:|--:|
| Times | 5 | 5 | 5 |
| Flows that were answered before the kill | 236 | 534 | 1150 |
| Of those lost | 0 | 0 | 0 |
| From the start to the first answer, ms, median and longest | 1259 / 1295 | 1226 / 1229 | 1228 / 1230 |
| Runs that still go on after 20 s | 0 | 0 | 0 |

## Too much and broken

|  | Rust, published | Rust, glibc | Blood |
|---|--:|--:|--:|
| ping, 128 callers | 3,028.2/s, 0 wrong, 99% in 77 ms | 5,283.4/s, 0 wrong, 99% in 42 ms | 641.6/s, 0 wrong, 99% in 370 ms |
| ping, 512 callers | 2,903.0/s, 0 wrong, 99% in 726 ms | 2,886.0/s, 0 wrong, 99% in 350 ms | 657.6/s, 0 wrong, 99% in 1,129 ms |
| list, 128 callers | 40.6/s, 0 wrong, 99% in 2,000 ms | 54.8/s, 0 wrong, 99% in 2,000 ms | 31.8/s, 0 wrong, 99% in 2,000 ms |
| run_math, 60 callers | 17.4/s, 0 wrong, 99% in 2,000 ms | 2.2/s, 0 wrong, 99% in 2,000 ms | 12.6/s, 0 wrong, 99% in 2,000 ms |
| run_math, 128 callers | 5.4/s, 42 refused: 64 runs is the most, 99% in 2,000 ms | 0.2/s, 11 refused: 64 runs is the most, 99% in 2,000 ms | 2.8/s, 0 refused: 64 runs is the most, 99% in 2,000 ms |
| run_each, 32 callers | 0.0/s, 0 wrong, 99% in 0 ms | 0.0/s, 3 wrong, 99% in 0 ms | 0.0/s, 0 wrong, 99% in 0 ms |
| import, 64 callers | 104.6/s, 0 wrong, 99% in 912 ms | 19.8/s, 0 wrong, 99% in 2,000 ms | 73.4/s, 0 wrong, 99% in 1,284 ms |
| the runs left over end | yes, 91 ms | yes, 3,605 ms | yes, 998 ms |
| big_each | succeeded, 7,200 ms | succeeded, 8,394 ms | succeeded, 784 ms |
| big_text | succeeded, 502 ms | succeeded, 354 ms | succeeded, 402 ms |
| big_long | succeeded, 5,134 ms | succeeded, 5,477 ms | succeeded, 794 ms |
| deep | refused | refused | refused |
| broken requests | 24 of 24 refused | 24 of 24 refused | 24 of 24 refused |
| after it | answers, same process | answers, same process | answers, same process |

## Half a minute after it all

|  | Rust, published | Rust, glibc | Blood |
|---|--:|--:|--:|
| Memory, MB | 135.7 | 2057.0 | 419.9 |
| Highest, with the pages of the program, MB | 309.5 | 2271.8 | 449.5 |
| CPU at rest, % | 38.8 | 0.2 | 0.2 |
| Disk, MB | 96.6 | 111.6 | 476.6 |
