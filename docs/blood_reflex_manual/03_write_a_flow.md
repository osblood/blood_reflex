# Write a flow

**A flow is a list of named values. Each line says what a value is, and Reflex finds out in which order to work.** Two lines that do not need each other run at the same time. You do not have to say that.

Every flow in this chapter was checked by the compiler of the running service, and all but the first were run. The names begin with `test_`, so that you can find them and throw them away.

## Calls and calculations

```hflow
# Every company in one look, and the deals that will probably come in.
flow company_check "Check every company"

companies = blood_business.crm.company_list_full()
deals = blood_business.deals.deal_list_full()

likely = deals.filter(d, has(d.probability) && d.probability >= 50)

output names = companies.map(c, c.name)
output coming_in = likely.map(d, d.name)
```

- The first line that is not a comment is `flow name "Title"`. A name has small letters, digits and `_`.
- A **call** has always three parts, `service.domain.method`, and its arguments have names: `job_logs(req={sid=s, lines=20})`. It always gets a name on the left.
- A **calculation** is an expression in CEL, a small language of Google for conditions. It has `filter`, `map`, `size`, `sortBy`, `format` and many more.
- `output name = …` gives a result, `output name` gives a step with that name.
- A comment stands directly above the line that it explains. It is kept as the description of that line.

## Which methods are there?

Ask the router. For every service it writes a page with all methods and types in the notation of hflow:

```bash
curl -s --unix-socket ~/hero/var/sockets/local/hero_router/rpc.sock \
  http://local/local/hero_proc/hflow/jobs/interface.hflow
```

```text
hero_proc.jobs.job_list_full() -> [Job]
hero_proc.jobs.job_get(sid: string) -> Job
```

`arg?` may be left out, `[Job]` is a list, `'a' | 'b'` is one of these words. In the window, the page *Catalog* shows the same.

<!-- mdbooklet:image width="100%" align="center" caption="Service Catalog in Hero Navigator: browse live services, domains, and actions discovered by hero_router, or press Enter to search by meaning." -->
![Live Service Catalog in Hero Navigator](img/06_catalog.png)

## Inputs

| You write | It means |
|---|---|
| `input key: string` | Must be given |
| `input lines: i32 = 20` | May be left out, then it is 20 |
| `input job: hero_proc/jobs/Job` | A type of a service, always with its full name |

The usual types are `string`, `int`, `number`, `bool`, `[T]` for a list and `{a: int, b?: string}` for a record. A name that you use and do not declare becomes an input by itself; the compiler tells you.

## The same for each item

`each` runs another flow once for every item of a list. That flow may stand in the same file.

```hflow
# The jobs that failed, and the last log lines of each.
flow test_failed_job_logs "Logs of failed jobs"
folder manual/examples

input lines: i32 = 20        # log lines per job

jobs = hero_proc.jobs.job_list_full()
failed = jobs.filter(j, j.status == 'failed')

# One helper flow for each job, four at a time.
logs = each failed -> job_tail(job=item, lines=lines)
    parallel 4
    max 50
    mode collect

output count = size(failed)
output logs

# The last log lines of one job.
flow job_tail "Tail one job"
input job: hero_proc/jobs/Job
input lines: i32
sid = validate job.sid as string
tail = hero_proc.jobs.job_logs(req={sid=sid, lines=lines})
output tail
```

With `mode collect` one bad item does not stop the rest: each result is `{ok, value?, error?}`. Without it, the first failure ends the step. `validate … as string` looks while it runs whether the value is there, and is a step of its own.

A short body can stand in place, between `each` and `end`:

```hflow
# The three services with the longest names.
flow test_each_in_place "How long are the names?"

services = hero_router.services.service_brief_find(filter={status='healthy'})

lengths = each services as s
    parallel 4
size_of = size(s.service_id)
value {name=s.service_id, letters=size_of}
end

output longest = lengths.sortBy(x, -x.letters).slice(0, 3)
```

Inside the block the lines are not indented; only what belongs to one step is, such as `parallel 4`. Written like this it goes one by one, unless you say `parallel`.

## Two ways

```hflow
# Which kind of day it is, and a line that says so.
flow test_route "Take one of two ways"

input failed: int
input who: string = 'team'

route = branch
    bad: failed > 0
    good: else

warn = 'Hello %s, %d jobs failed'.format([who, failed])
    when route.bad
fine = 'Hello %s, all is well'.format([who])
    when route.good

line = join route
    bad: warn
    good: fine

output line
```

`branch` chooses, `when` ties a step to a choice, and `join` brings the ways together again. For a simple value `condition ? a : b` is enough.

## When a step fails

A failure ends the run, unless a step deals with it. Reading `err.ping` makes a step the one that does:

```hflow
# Is hero_proc there? When it is not, say so and go on.
flow test_fallback "Go on after a failure"

ping = hero_proc.system.ping()
    timeout 5s
    no retry

sorry = 'hero_proc gave no answer: ' + err.ping.message

state = join ping
    ok: 'hero_proc answers'
    failed: sorry

output state
```

## Order, trying again and cleaning up

Steps that change something need an order that no value shows. Say it with `after`:

```hflow
# Store a value, read it back, and take it away again whatever happens.
flow test_roundtrip "Round trip of a key"
on_failure fail_fast

input key: string     # the key to use
input value: string   # the value to store

stored = hero_db.kvs.redis_set(req={key=key, value=value, db=0})
    timeout 10s
read = hero_db.kvs.redis_get(req={key=key, db=0})
    after stored
    retry 5 every 1s
    expect read.?value.orValue('') == value

finally
cleanup = hero_db.kvs.redis_del(req={key=key, db=0})

output found = read.?value.orValue('')
```

| Line under a step | What it does |
|---|---|
| `after a, b` | Wait for these steps, without reading them |
| `timeout 10s` | For one attempt. Without it: 30 seconds |
| `retry 5 every 1s` | At most 20 attempts. Only for calls that may be done twice; others get one |
| `no retry` | One attempt |
| `expect …` | The answer counts only when this is true |
| `guard …` | Skip the step when this is not true |
| `node name` | Call the service on another Hero |

Steps after `on fail` run when the main steps did not succeed. Steps after `finally` always run.

## Wait until something is so

```hflow
# Look until nothing runs any more, ten times at most.
flow test_wait_quiet "Wait until it is quiet"

looked = 0
busy = 0
loop
    max 10
    delay 2s
    timeout 1m
counts = hero_proc.system.job_counts()
busy = counts.?running.orValue(0)
looked = looked + 1
until busy == 0

output busy
output looked
```

A loop must have a `max`. When it does not get there, the run fails and says so. It really did when we ran this one on a busy machine: `loop did not converge in 10 iterations`.

## Text, and a helper of your own

```hflow
# A page of text from what the services said.
flow test_page "A short page"

fn plural(n: int, word: string) -> string = n == 1 ? '1 ' + word : string(n) + ' ' + word + 's'

services = hero_router.services.service_brief_find(filter={})
stats = hero_proc.system.job_counts()

page = """
    # Today

    {{ plural(size(services), 'service') }} known, {{ plural(stats.?failed.orValue(0), 'job') }} failed.
    """

output page
```

`fn` is a calculation with a name. It sees only what you give it, and it cannot call a service.

## In Python or JavaScript form

The same flow can be written as `pyflow` or `jsflow`, which look like Python and JavaScript. It is only another way to write it: no Python and no JavaScript runs. `define.flow_convert` turns one form into another:

```bash
reflex define flow_convert "$(jq -nc --rawfile c hello.hflow '{req:{from:"hflow",to:"pyflow",content:$c}}')" | jq -r .content
```

## Where flows live

- **In the store of Reflex**, after `flow_import`. Each change makes a new revision.
- **In a service**: `services/<service>/flows/<flow>/<flow>.hflow`. It is carried inside the program and started as `<service>/flows/<flow>`, without an import. This service carries thirteen.
- **In a repo** with a `config.toml` and a folder `flows/`: see `hreflex run` in the [reference](07_reference.md).
