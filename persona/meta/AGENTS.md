# AGENTS.md — meta

This folder contains metadata about Hero modules and the personas that use them.

- `meta/all/` — one file (one page) per meaningful Hero module: what it is for, and each domain with its purpose lines.
- `meta/persona/` — one file per persona, listing the modules that matter to that persona.
- `meta/domain_instructions/` — optional, one file per module: extra rules for writing the flow, per domain.
- `meta/domain_instructions_fetch/` — optional, one file per module: per domain, a request hero_reflex runs as a nested ask; its text joins the draft prompt.
- `meta/service_system_instructions/` — one file per module with self-administration domains, kept off the normal menu.

---

## Module files (`meta/all/`)

One module is one page, `meta/all/<module>.md`: the heading, one description paragraph, then the domains. It is easier to edit and review than two files, and selection no longer needs the two apart.

Selection is **one step**: the model sees the persona's modules, each with its description and all its domains, in one prompt, and names module + domains per part. (A two-step variant, the service first from descriptions alone and then the domains of each part, was measured worse and slower and was removed from hero_reflex and from `research/`.) So every page has to work as a menu entry on its own: a model reads the description to pick the module and the domain lines to pick the domains.

A meaningful module is a runnable Hero service or end-user app with a distinct user-facing purpose. Skip pure libraries, editor plugins, template/example repos, test harnesses, SDK-only crates, declaration-only repos, and frontend-only repos that are folded into another module (for example `hero_eye_js` is part of `hero_eye_ui`). A repo with no RPC service has no page.

The module name, and so the file name, is the service id hero_router lists for the server: the directory of its rpc socket, not the repo name. Most repos match (`hero_proc` → `hero_proc`), some do not: `hero_forge_client` serves `hero_forge_api_server`, `hero_sync_webdav` serves `hero_sync`, `hero_eye` serves `hero_eye_ui` and `hero_eye_data`. The first line of the file must be `## <file name>`, so `hero_forge_api_server.md` starts with `## hero_forge_api_server`. hero_reflex checks every chosen module against that list, so a wrong name makes the module unusable.

### Goal

Given a Hero module (service id), produce `meta/all/<module>.md` that tells a model what the module does for a user and which domains to use for what.

### What goes in the menu, and what does not

The menu is for choosing. Say what a user can do with a domain, in a user's words, and make it true to the code.

- **Write from the code, not from the name.** Read the domain's real methods (its `openrpc_<domain>.json` or `oschema/<domain>/`) and name what they do. A domain whose lines leave out a capability it has will not be chosen for it: `hero_code.git` did not say it reads the commit history (`commit_list`, `diff_get`, `file_blame`), so "show the last 5 commits" went to `hero_code.code`.
- **Self-administration domains do not go in `meta/all/`.** A module's domains that administer the module itself (`system`, `admin`, `meta`, `logs`, its own `jobs` / `job`, and similar: its health, status, settings, its own jobs or log) are irrelevant for ordinary selection and are **not listed** in its page. They go in `meta/service_system_instructions/<module>.md` instead (see below). A flow that starts something and waits for it polls the status call of the domain that started it; it does not need the jobs domain. Exceptions that stay in `meta/all/`: a module whose purpose *is* jobs (`hero_proc`'s `jobs`), and a domain named `system` that is really about something else (`hero_system_sal`'s `system` is the machine: host info, stats, disks). Leave out a domain that is deprecated, one that only forwards to another module (hero_code's `secrets` is hero_router), and an empty oschema directory.
- **One owner per capability.** When two modules or domains touch the same thing, say in the line whose scope it is and, where a model could pick wrong, point to the owner: hero_code `file` is the code workspace, hero_system_sal `path` is any file on the machine; hero_router `services` is service discovery and docs, not process state (that is hero_proc); hero_proc `jobs` reads the log lines of one job or service, hero_proc `logs` searches all log entries. hero_system_sal is about the operating system only — files, OS processes, network, packages, OS users, containers; Hero services, their processes, jobs and logs belong to hero_proc, secrets to hero_router, git and repositories to hero_code and hero_forge_api_server, so its lab and Hero domains (build, repo, forge, service, proc, secrets, release, check, blueprint, install, lab, rust_builder, git) stay out of its file.
- **Do not claim what a domain does not do.** A line that says "pull, push, tag, search" on a domain that only manages the repository list pulls requests that belong to `git` and `file`.

### Prompt template

Use this prompt verbatim, replacing `{{module}}` with the module name:

```
Create or update meta/all/{{module}}.md for the Hero module `{{module}}`.

Follow these steps:
1. Decide whether `{{module}}` is a meaningful module. If it is a pure library, editor plugin, template/example repo, test harness, SDK-only crate, declaration-only repo, a repo with no RPC service, or a frontend-only repo that belongs inside another module, stop and do not create a file.
2. Read the module's skill file, README.md and hero_repo.toml to understand what a user can do with it. Take the module name from the server's `[[services.sockets]]` entry: a bare `rpc` socket means the repo's `name`, a `<dir>/rpc` socket means `<dir>`.
3. List every OpenRPC domain from the service's oschema/ directories (usually under crates/<server>/oschema/). For each domain read its intent.otoml AND its real methods (openrpc_<domain>.json).
4. Write a user-facing module description in plain language, maximum 400 characters. Describe what a user can achieve, not how it is built. Do not mention storage engines, protocols, vendors or upstream services.
5. For every domain write one to three human-written purpose lines that say what a user can do with it, in plain language, true to its methods. Use the domain's intent.otoml summary and purposes as source material, but rewrite them.
6. Leave the module's self-administration domains (system, admin, meta, logs, its own jobs / job, and similar) out of this page, unless the module's purpose is jobs (hero_proc) or the domain is really about something else (hero_system_sal's `system`). Write them in meta/service_system_instructions/{{module}}.md instead.
7. Leave out a domain that is marked deprecated, one that only forwards to another module, and an empty oschema directory.
8. If the repo has more than one rpc server (for example hero_eye has both a UI server and a Data server), write one file per server, each named by its own service id (`hero_eye_ui.md`, `hero_eye_data.md`).
9. Check the other modules' files for overlap: every capability has one owner module. When two modules or domains touch the same thing, say in the purpose line whose scope it is, and point at the owner when a model could pick wrong.

Output the file in exactly this format, meta/all/{{module}}.md:

## {{module}}

<user-facing description, max 400 chars>

- <domain_name>
  - <purpose line 1>
  - <purpose line 2>
- <domain_name>
  - ...

Rules:
- No implementation details, protocol names, vendor names or storage engines in the description or domain lines.
- Keep domain purpose lines short and user-oriented.
- Save the file, and update every persona file that names the module if it was renamed.
- Then measure: `cd research && make run EXP=menu` (selection only) and compare with the last run (`make compare EXP=menu`).
```

### File format reference

```markdown
## name of module e.g. hero_db

meaningful description of what purpose is of the module looking at it from a user perspective, what can I do with it no longer than 400 chars

- $domain_name
  - purpose line 1, but human written
  - purpose line 2...
- $domain_name
  - ...
```

The parser is strict (`persona.rs` `parse_module`, `research/src/select_lab/meta.py`): the first line is `## <file name>`, then the description (max 400 characters), then `- <domain>` lines, each with at least one `  - <purpose>` line. A stray line, a duplicate domain or a domain without a purpose fails every call with the file and line.

### Maintenance

Update a module's page whenever its user-facing purpose changes, a domain is added, removed or deprecated in its oschema tree, its methods change what the domain can do, or its repo or socket is renamed. A domain listed here that the service no longer serves makes hero_reflex refuse the request.

Measure a change before keeping it: `cd research && make run EXP=menu`. Misses show in the run's jsonl: `expected` against `chosen` per case. A domain chosen when it should not be usually means its lines claim too much; a domain missed usually means its lines leave out what the code can do.

---

## Service system instructions (`meta/service_system_instructions/`)

One file per module that has self-administration domains, `<module>.md`, in the same format as a module page: `## <module>`, a description, then the domains with their purpose lines. It holds only the domains that administer the module itself (health, status, settings, its own jobs and log, ...), the ones kept out of `meta/all/`.

These domains are for a request that is clearly about the service it is in — "is hero_db healthy", "show hero_code's jobs", "change hero_reflex's limits" — and then one or several of them may be used. A request that merely uses the module (build a repo, ask a model, store a record) never needs them. The description says so: `Use them only when the request explicitly asks about <module> itself; never as a step of ordinary work done with it.`

This folder is not part of the normal menu. While the selection runs, hero_reflex asks in parallel (`prompts/select_system.md`) whether the request is an admin, system, log or job action on a service itself, offering the system pages of the services that run here. Only when it names services is the selection made again, with those services' system domains added to the menu (to the module when the persona has it, else the system page as a module of its own). A file here must name a module that has a page in `meta/all/`, and none of its domains may also be on that page; the parser refuses otherwise. `research/` does not read this folder yet.

---

## Domain instructions (`meta/domain_instructions/`)

Optional, one file per module, `<module>.md` (the name of its `meta/all/` page). It holds what a model needs to know to *use* a domain correctly that the interface alone does not say: a value that is always required, how to name things, which call to use for what. Selection never reads it; the draft does.

The file is `## <domain>` sections and nothing else; only the domains that need instructions get one. Each section is free Markdown. When a domain is chosen, its section goes into the draft prompt right after that domain's `interface.hflow`, headed `Instructions for <module>.<domain>`, so the model knows which service and domain it is for.

Lines starting with `> ` are also for the user: when the compile stops because the request leaves a required value open ("which collection?"), they are added to that message, so say there how the user can find the value (for example which request lists the candidates).

```markdown
## collections

A collection is addressed by its name and its type. If the request does not name it,
declare `input collection_name: string` with no default; never guess one.
To show which exist, call `list` or `registered`.

> To see which collections exist, ask "list the slides collections", then ask again naming one.
```

The parser is strict (`persona.rs` `parse_instructions`): the file name must be a module in `meta/all/`, every section a domain listed on that page, no text before the first section, no empty or repeated section. `research/` reads the same files (`draft.py` `instructions`).

---

## Fetched domain instructions (`meta/domain_instructions_fetch/`)

Optional, one file per module, `<module>.md`, in the same strict format as `meta/domain_instructions/`: `## <domain>` sections and nothing else. The domain is on the module's `meta/all` page or on its `meta/service_system_instructions` page. Each section is not a rule but a **request** in plain words, an "ask", for current reference text the static files cannot hold (for example the right commands of an app with hundreds of them).

No module has a file here now. The example below was written for the plain ArtCraft app servers (`hero_artcraft_gridcraft`), which are parked. The `_typed` servers that replaced them expose every engine command as its own typed method, so they need no fetched command help.

The one placeholder is `{{request}}`: the user's request of the ask that chose the domain, put in verbatim. Any other `{{...}}` is a parse error.

```markdown
## gridcraft

In module hero_artcraft_gridcraft, domain gridcraft: call `command_list` to get every command id.
Then ask a language model (hero_broker_ai chat, one call) which of those command ids
this task needs, answering with the ids only, comma separated, and give it the
command list and the task. The task: {{request}}
Keep only the answered ids that are in the command list, call `command_help` for each
of them, and return their help texts joined with a blank line between them, as one
Markdown string: the flow's only output.
```

When it runs: as soon as the selection has chosen a (module, domain) with a section, hero_reflex runs the request as a **nested ask**: a full persona run (select, draft, check) on a persona whose menu is that module plus `hero_broker_ai` `chat` (hflow has no AI step of its own; a model is asked with a call to the broker), then the flow is stored and run with no inputs. Its one output must be a non-empty string. The nested asks run concurrently with each other and with fetching the interfaces; the draft waits for all of them. The text goes into the draft prompt right after that domain's static instructions, headed `Fetched for <module>.<domain> (current reference from the service; ...)`.

- **No recursion.** A nested ask fetches nothing itself and skips the admin check (`select_system`).
- **Cache.** The text is kept in memory for 10 minutes per (module, domain, request with `{{request}}` filled in); a repeated ask reuses it without a nested ask. A restart empties it.
- **Failure.** A nested ask that fails, or whose output is not one non-empty string, fails the whole ask with an error naming `<module>.<domain>` and the request; there is no "continue without". The fetched text counts toward the draft's context cap (200,000 characters) like the rest; over it, the ask fails and the error lists each fetched text's size. So ask for the part that is needed, not a whole manual (gridcraft's `rpc_help` alone is ~48 KB, vectorcraft's ~280 KB).
- **Trace.** Every nested ask is on the ask's live trace (`fetch` events, and its model calls marked `fetch <module>.<domain>`), and on the result as `fetches`: module, domain, request, cached or not, characters, duration, cost, the flow and its run.

The parser is strict (`persona.rs` `parse_fetch`). `research/` does not read this folder.

---

## Persona files (`meta/persona/`)

A persona is a role or user type. Each persona gets its own file named `<persona>.md`.

The file maps the persona to the set of Hero modules that are interesting or relevant for that persona. A model can use these files to decide which modules to offer for a given user or task.

### File format

```markdown
## persona_name

short description

- module 1
- module 2
- module 3
```

Each bullet under the description is a module (a file in `meta/all/`) that is interesting for this persona.

### Rules

- One file per persona. The filename is the persona name in snake_case, for example `developer.md` or `site_reliability_engineer.md`.
- The `## persona_name` heading inside the file should match the filename in readable form.
- Keep the description short: one or two sentences about the persona's goals.
- List only module names that exist in `meta/all/`. Use the bare module name (e.g. `hero_code`, `hero_db`).
- Do not list individual OpenRPC domains or methods here — only whole modules.
- Order the modules by relevance if you can, but a plain list is fine.

### Maintenance

Update a persona file when a new module becomes relevant to that persona, or when a module is removed from `meta/all/`.
