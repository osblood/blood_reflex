# When the compiler says no

**A flow that is not right does not start. The answer names the place, the reason and, where it can, the repair.** All errors in this chapter are real answers of the running service.

## One example

This flow looks fine:

```text
likely = deals.filter(d, d.probability >= 50)
```

It is refused:

```text
error OPTIONAL_VALUE  step likely, line 7
left operand may be absent; guard with has() (at offset 18)
write `has(d.probability) ? d.probability : <default>` instead of `d.probability`
```

Some deals have no probability. A script would stop on the first of those, some day. Here you must say what has to happen. Either of these is good:

```text
likely = deals.filter(d, has(d.probability) && d.probability >= 50)
likely = deals.filter(d, d.?probability.orValue(0) >= 50)
```

## How to read an answer

`check_document` gives `valid` and a list `diagnostics`. Each has a `severity`:

| Severity | Meaning |
|---|---|
| `error` | No plan is made, and nothing can run |
| `warning` | It can run, but look at it |
| `info` | Something was filled in for you, such as an input that you did not declare |

`code`, `step`, `line` and `message` say what and where. `suggestion` says it in words, and `fixes` holds repairs that a program can put in. Begin with the first error: a later one is often only its result.

## The errors you will meet

| You wrote | Code | Repair |
|---|---|---|
| `hero_proc.jobs.jobs_list_full()` | `UNKNOWN_METHOD` | It proposes `job_list_full`. Look the name up in the catalogue |
| `job_logs(req={lines=20})` | `MISSING_FIELD` | Give `sid` too. The repair makes it an input |
| `job_logs(req={sid='0001', lines='many'})` | `CONSTRAINT_WIDER` | `lines` is a number. Give one, or narrow it with `validate … as i32` |
| `ping(loud=true)` | `UNKNOWN_ARG` | Take it out |
| `jobs.map(j, j.nam)` | `CEL_TYPE` | The message lists all fields of a job |
| `j.status == 'broken'` | `LITERAL_INVALID` | The message lists the words that are allowed |
| `jobs[0]` | `EMPTY_LIST_INDEX` | `size(jobs) > 0 ? jobs[0] : ''` |
| `hero_proc.system.ping()` without a name | `DOC_INVALID` | `ok = hero_proc.system.ping()` |
| `a = 3` where `a` is an input | `DOC_INVALID`, with `NAME_CLASH` in the text | Another name |
| `t = now()` | `FLOW_BODY` | There is no clock. Give the time as an input |
| A `loop` without `max` | `LOOP_UNBOUNDED` | `max 20` under `loop` |
| An output of a step that only one arm of a `branch` has | `BRANCH_NOT_TAKEN` | Bring the arms together with `join` |
| A comment with an empty line below it | `DOC_INVALID` | Put it directly above a line |

## Warnings worth a look

| Code | What it tells you |
|---|---|
| `UNORDERED_WRITE` | Two steps name the same thing, one of them changes it, and neither waits. Add `after` |
| `RETRY_UNSAFE` | You asked for more attempts, but doing this twice may do harm. It gets one |
| `STEP_UNUSED` | Nobody reads this value |
| `LOOP_NO_TIME_LIMIT` | The loop has rounds, but no limit in time. Add `timeout` |

`UNORDERED_WRITE` only sees the same literal value in both steps. It cannot know that two methods touch the same thing in another way: the order is your work.

`check.check_codes` gives all codes with their meaning and usual repair.

## Let something else repair it

- **In the editor** of the window you see the answer beside the text. For a program there is `check.check_complete`, which gives what can stand at a place.
- **`check.check_autofix`** puts in the known repairs, and asks a model for the rest, at most three rounds. It stores nothing: you get the new text back. We gave it a flow with a wrong method name and `jobs[0]`. It came back right after two rounds, for less than half a cent.

```bash
reflex check check_autofix "$(jq -nc --rawfile c broken.hflow '{req:{content:$c, note:""}}')" | jq -r '.valid, .content'
```

## What it cannot see

The compiler knows names, types, missing values and rights. It does not know what you meant. A flow that adds up the wrong column is a right flow. Look at the first run.
