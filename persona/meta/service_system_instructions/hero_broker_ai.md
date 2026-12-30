## hero_broker_ai

Domains that administer hero_broker_ai itself: its health, status, settings, own jobs and log. Use them only when the request explicitly asks about hero_broker_ai itself; never as a step of ordinary work done with it. One request may need one or several of them.

- admin
  - operator admin of the AI gateway itself: its config, API keys, providers and their keys, GPU nodes, tiers, prices, logs and metrics
- meta
  - version, uptime, sockets and health of the AI gateway itself
- defaultconfig
  - the central models config the AI gateway runs from: fetch and store it, read it, download it as a file
