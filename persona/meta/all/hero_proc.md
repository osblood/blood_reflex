## hero_proc

The process supervisor: it starts, stops and restarts Hero services and runs jobs, scheduled jobs and multi-step runs on this or a remote machine. Ask it what it supervises, why a service it runs keeps dying, the logs of its services and jobs, its terminal sessions and its SSH keys. A service's own health, stats, data and jobs are asked from that service.

- jobs
  - list, start, stop and restart Hero services and the processes hero_proc runs for them
  - create, inspect, retry and cancel jobs, runs and scheduled jobs, with their cpu and memory use
  - read the log lines of one job, run or service, and why a service is blocked or waiting
  - show the services tree with their dependencies, and whether a service is running
- logs
  - search, count and follow log entries across all sources by text or source (for the log lines of one job or service use jobs)
- registry
  - see which services are registered on this machine, from their service manifests
  - load, compare and export the registered service manifests
- ssh
  - manage the SSH keys and known hosts hero_proc uses to reach other machines
  - run commands, copy files and open tunnels on a remote host as jobs
- terminal
  - open, split, attach and kill named shell sessions
  - read the screen of a session, type into it and stream its output
- pty
  - low-level terminal stream of a job: read output, send input, resize and take the writer lease
