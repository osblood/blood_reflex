## hero_system_sal

Work with the operating system of a machine: files and folders, archives, programs and OS processes, network checks, disks and host stats, OS users and packages, containers and Hero container images. It is about the machine itself, not about Hero services: for Hero services, their processes, jobs and logs use hero_proc, and for secrets hero_router.

- path
  - read, write, copy, move, delete, find, search and watch any file or directory on the machine
  - check sizes, disk usage, hashes, links, owners and permissions
- archive
  - pack, unpack and list tar, zip and compressed archives
- cmd
  - run a program with arguments, stream its output, send it input and signals
  - find where a program is installed
- process
  - list, inspect, signal and kill operating-system processes, show the process tree, wait for one to exit
  - find which OS process owns a port or a unix socket
- net
  - check interfaces, routes, who listens on a port, whether a port is free, DNS, and whether a host or URL answers (TCP or HTTP), or wait until a URL answers
  - the overlay network node itself (its address, peers, routes, messages) is the mycelium module, not this domain
  - download files from a URL
- user
  - list and manage operating-system users and groups and their limits
  - set up a host and its Hero users, and verify or repair them
- package
  - install, remove, search, update and upgrade operating-system packages
- container
  - run, stop, inspect, exec into, export and commit containers, read their logs, and manage their images (pull, push, build, tag, save, load, import), volumes and networks
  - build repeatable Hero container images of the hero stack from a Docker engine, follow or resume the build, and list past builds
  - run a Hero image on a free host port and get its URL, run commands in it, and export or import such a container or image as a file
- git
  - inspect local git repositories on disk: commit history, commit details, diffs, file blame, grep, working-tree status, branches and tags
  - stage paths, create commits, apply patches, checkout paths, stash, tag, reset and revert in a local repository
- btrfs
  - inspect btrfs mounts and space, and manage subvolumes, snapshots and quotas on Linux hosts
- shared
  - mount and manage shared host directories
- system
  - information about the machine: host details, live cpu and memory stats, disks, Hero paths and environment
