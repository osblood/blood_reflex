## hero_node_fabric

Operate the fleet of machines that power the Hero stack: see their state and who can reach them, push access grants, run actions on them, register build and compute providers, install or update Hero software, and track health across the fabric. Machines and users themselves are defined in hero_directory.

- identity
  - see what each user can reach across the nodes, and which grant or group gives it
- nodes
  - list the machines of the fabric, their state and statistics, the ssh command to reach each, access grants, and actions like reboot
- providers
  - register providers and provider groups, map them to nodes, and check health
- rust_builders
  - find built binaries, the commit they were built from and where to download them
- compute
  - install and manage hypervisors and the VMs running on them
