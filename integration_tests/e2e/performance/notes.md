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
