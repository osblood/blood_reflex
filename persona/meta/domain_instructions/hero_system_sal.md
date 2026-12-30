## git

`repo_discover` requires an absolute `root` directory (`root=''` is rejected), and
walking `/` or a high `max_depth` scans the entire filesystem and takes 10–20 seconds
per call.

- **Never pass `root='/'`** (or `/Users`, `/home`, `/System`) to `repo_discover`, and
  never use `max_depth=8` on a broad directory.
- To find Hero repositories on disk, get the code directory first via
  `hero_system_sal.system.system_paths()` (using its `code` field, e.g. `paths.code`)
  and pass that as `root` with a shallow `max_depth` (`1` or `2`).
- If `hero_system_sal.system` is not in scope and the request does not give an
  absolute path, declare `input root: string` with no default rather than scanning `/`.
- When inspecting several named repositories under the same code root, discover once
  under `paths.code` (with `max_depth=2`) or address `paths.code + '/' + repo_name`
  directly instead of running parallel full-disk `repo_discover` calls.
