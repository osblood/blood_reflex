## hero_forge_api_server

The remote forge, the shared code server: create and manage repositories there, their branches, files, issues, pull requests, labels, milestones and project boards, organisations, teams and users, and see CI workflow runs and their logs. To read, search or change code in a repository checked out on this machine, use hero_code.

- repo
  - list, create, edit and delete repositories on the forge, yours or an organisation's
  - bring an organisation's repositories to the standard shape: archive old ones, reconcile labels and milestones, with a dry run first
- branch
  - list, create and delete branches of a forge repository
- commit
  - browse the commit history of a branch, tag or commit on the forge
- file
  - read, create and update files in a forge repository, or commit several file changes at once
- issue
  - find, open, edit, close, lock and delete issues of a forge repository, and change many at once
  - comment on issues, assign people, add or remove labels, attach files and see the edit history
- pull
  - open, edit and merge pull requests and see their changed files
  - review a pull request and resolve review comments
- label
  - manage the labels of a forge repository, or bring it to a wanted label set
- milestone
  - manage the milestones of a forge repository, their due dates and state
- project
  - manage project boards of a repository or organisation, their columns and the issues on them
- actions
  - see CI workflow runs, their jobs and job logs, and why a run failed
- release
  - list, inspect and create releases of a forge repository, upload or download release assets, and look up the commit of a tag
- deploykey
  - list, add and remove SSH deploy keys on a forge repository
- report
  - collect and generate forge activity reports per person, group and team as Markdown, HTML, charts and ebooks
- org
  - list, create, edit and delete organisations and see their members
- team
  - manage organisation teams and who is on them
- user
  - see who you are signed in as, and manage forge user accounts and passwords
