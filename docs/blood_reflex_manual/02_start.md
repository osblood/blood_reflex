# Start

**You need a Hero with `hero_router` and `hero_proc`, and the language Blood in version 0.0.28.** The router must be of 29 December 2026, 17:40 or later: with an older one the flows that services carry are not found.

## Install

The repo needs two others beside it: `blood_lib` and `blood_oschema`.

```bash
cd ~/hero/code/blood_reflex
make setup          # looks whether Blood, the libraries and the tools are there, and installs what is missing
make run            # builds hreflex, puts it in ~/hero/bin and starts it under hero_proc
hreflex --health
```

It runs now as the service `blood_reflex`, with data of its own. An existing `hero_reflex` is not touched. How it can take the place of that one is in [Blood and Rust](09_blood_and_rust.md).

## Look at it

The screens are the app *Reflex* in Hero Navigator. The app is carried inside the program: there is nothing else to install. It talks to the service with the name `hero_reflex`.

![The flow editor: the text on the left, the steps and the answer of the compiler on the right](images/reflex-editor.webp)

## Call it

Everything in this book can also be done from a shell. The router answers JSON on its socket. This small function is used in all chapters:

```bash
# reflex DOMAIN METHOD PARAMS
reflex() {
  jq -nc --arg m "$2" --argjson p "$3" '{jsonrpc:"2.0",id:1,method:$m,params:$p}' |
  curl -s --unix-socket ~/hero/var/sockets/local/hero_router/rpc.sock \
    "http://local/local/hero_reflex/api/$1/rpc" \
    -H 'Content-Type: application/json' --data-binary @- | jq 'if .error then .error else .result end'
}

reflex system system_ping '{}'        # "pong"
```

When it runs beside another one on your machine, write `blood_reflex` in the address.

## A first flow

Put this in a file `hello.hflow`:

```hflow
# Two sums and a greeting: it needs no service.
flow test_hello "Hello, Reflex"

input name: string = 'world'    # who to greet
input n: int = 4

double = n * 2
square = n * n
line = 'Hello %s: %d and %d'.format([name, double, square])

output line
output total = double + square
```

Check it, store it and run it:

```bash
doc() { jq -nc --rawfile c "$1" "{req: ({format:\"hflow\", content:\$c} + $2)}"; }

reflex check check_document "$(doc hello.hflow '{save:false, store:false}')" | jq '.valid, .diagnostics'
reflex define flow_import "$(doc hello.hflow '{overwrite:true, note:""}')"
# { "errors": [], "flow_sid": "1i501", "revision": 1 }

reflex run run_flow '{"req":{"flow_sid":"1i501","inputs":"{\"name\":\"Ada\",\"n\":5}","label":""}}'
# { "error_count": 0, "errors": [], "plan_sid": "1kz01", "run_sid": "1bgn", "started": true }

reflex run run_wait '{"req":{"run_sid":"1bgn"}}' | jq '.status, .outputs.preview'
# "succeeded"
# "{\"line\":\"Hello Ada: 10 and 25\",\"total\":35}"
```

Your ids are others. `inputs` is a text that holds JSON, not JSON itself. Take the flow away again with `reflex define flow_remove '{"flow_sid":"1i501"}'`.
