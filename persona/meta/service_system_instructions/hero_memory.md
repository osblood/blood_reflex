## hero_memory

Domains that administer hero_memory itself: its health, status, settings, own jobs and log. Use them only when the request explicitly asks about hero_memory itself; never as a step of ordinary work done with it. One request may need one or several of them.

- jobs
  - hero_memory's own long-running jobs: list, inspect and cancel them
- logs
  - hero_memory's own operation log: list and clear it
- settings
  - hero_memory's own indexing: which model role indexes, stop or resume indexing, and preview what a re-index would cost
- system
  - identity and health of hero_memory itself
