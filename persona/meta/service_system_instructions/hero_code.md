## hero_code

Domains that administer hero_code itself: its health, status, settings, own jobs and log. Use them only when the request explicitly asks about hero_code itself; never as a step of ordinary work done with it. One request may need one or several of them.

- job
  - hero_code's own background jobs: list, read their logs, cancel and purge them
- logs
  - hero_code's own service log entries: read, count and list their sources
- system
  - admin functions of hero_code itself: health, stats, engine info and shutdown
