# Speed: Rust and Blood in a minute

Written by `compatibility_test/speed.py --save`; without `--save` it measures against these numbers. Rust 2df926bc87, Blood 1fafcbf9db, both release builds, 2026-12-30.

| What | At once | Rust, per second | Blood, per second | Blood is | Rust, CPU ms | Blood, CPU ms | CPU of Blood | Saved run: Blood is |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| ping, one caller | 1 | 2,648 | 2,219 | 0.8× | 0.04 | 0.06 | 0.7× less | 1.1×, CPU 0.9× less |
| ping | 32 | 5,987 | 5,953 | 1.0× | 0.03 | 0.05 | 0.7× less | 1.0×, CPU 0.7× less |
| read a flow of 60 steps | 8 | 1,650 | 1,826 | 1.1× | 0.90 | 0.14 | 6.3× less | 1.2×, CPU 5.6× less |
| list 100 flows | 8 | 772 | 1,648 | 2.1× | 4.39 | 0.87 | 5.0× less | 1.3×, CPU 4.2× less |
| check a flow of 60 steps | 8 | 146 | 341 | 2.3× | 26.05 | 8.57 | 3.0× less | 1.8×, CPU 2.4× less |
| store a small flow | 8 | 726 | 2,240 | 3.1× | 5.15 | 1.32 | 3.9× less | 3.9×, CPU 4.7× less |
| write a log line | 8 | 5,381 | 5,698 | 1.1× | 0.06 | 0.06 | 0.9× less | 0.9×, CPU 0.7× less |
| find 50 log lines | 8 | 140 | 552 | 3.9× | 10.30 | 1.95 | 5.3× less | 2.5×, CPU 3.4× less |
| run: four sums | 8 | 105 | 194 | 1.8× | 18.84 | 13.48 | 1.4× less | 2.2×, CPU 1.6× less |
| run: 20 calls in a row | 8 | 32 | 78 | 2.4× | 60.75 | 27.41 | 2.2× less | 2.3×, CPU 2.1× less |
| run: 50 rounds, 8 at a time | 2 | 6 | 18 | 3.0× | 279.58 | 73.94 | 3.8× less | 4.7×, CPU 5.3× less |

Highest memory: Rust 272 MB, Blood 116 MB. Program: Rust 110 MB, Blood 23 MB. Wrong answers: Rust 0, Blood 0. Load of the machine at the end: 9 on 16 processors.

CPU ms is the time of a processor for one answer, in the service itself: it says more than answers per second when the machine is busy.
