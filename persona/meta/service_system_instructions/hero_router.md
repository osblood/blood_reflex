## hero_router

Domains that administer hero_router itself: its health, status, settings, own jobs and log. Use them only when the request explicitly asks about hero_router itself; never as a step of ordinary work done with it. One request may need one or several of them.

- router
  - admin functions of hero_router itself: its status, the OS user it runs as, its live event streams, the surfaces of each service, its recent remote callers, and the MCP gateway endpoints and exchange log
- uicache
  - inspect and clear the local cache of UI bundles copied from remote routers
