# Code & Forge Audit Patterns

When auditing Hero repositories, CI pipelines, or Rust workspace dependencies:

## Service Selection
- **`hero_forge`**: Repository lists, Forgejo Actions CI run status, pull requests, and issue tracking.
- **`hero_code`**: Local workspace files, git status/branches, and Cargo dependency inspection.

## Tips & Tricks
1. **Wave 0 (Parallel Read-Only)**: Split CI status fetching (`hero_forge`) and workspace/dependency auditing (`hero_code`) into separate Wave 0 subflows so they run concurrently.
2. **Wave 1 (Join / Action)**: Wire the typed outputs of Wave 0 into a summary or issue-filing subflow. If `mutating_allowed: false`, emit only the audit summary and skip issue creation.
3. **Reuse `CheckedFlow`s**: Check Level 2 `Reusable Verified CheckedFlows` before drafting a new repo-audit subflow.
