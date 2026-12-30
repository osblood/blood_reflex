## hero_system_sal

Domains that administer hero_system_sal itself: its health, status, settings, own jobs and log. Use them only when the request explicitly asks about hero_system_sal itself; never as a step of ordinary work done with it. One request may need one or several of them.

- config
  - settings of hero_system_sal itself: read, change and reset them
- op
  - the operations hero_system_sal itself started: list, inspect, wait for, cancel, keep, delete and stream them, read their logs and stats, and search the archive of failed ones
- log
  - the hero_system_sal service log: tail, stream and search it, read or set its log level
