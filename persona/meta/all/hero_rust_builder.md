## hero_rust_builder

A remote build host for Rust code. Open a build session, sync your source tree to the host, submit and cancel cargo builds, read their logs, and fetch the published binaries, with the build host's disk cache managed for you.

- session
  - open, list and close the build sessions on the host
- sync
  - sync a source tree to the host, sending only what changed
- build
  - submit and cancel builds, read their logs, results and artifacts
- binary
  - find, fetch, remove and prune the published binaries per repo, branch and commit
- cache
  - disk use of the build caches and workspaces, rescan and clean up
