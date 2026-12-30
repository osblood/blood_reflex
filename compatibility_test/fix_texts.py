"""Documents with a mistake that the checker knows how to put right, at least one for every fix that it can give."""


def doc(body, head=""): return f'name = "test_fixes"\n{head}\n{body}'


def step(id_, kind, more): return f'[[steps]]\nid = "{id_}"\nkind = "{kind}"\n{more}\n'


def given(name, kind="string"): return f'[[inputs]]\nname = "{name}"\ntype = "{kind}"\nrequired = true\n'


GET = 'call = "hero_proc/jobs/job_get"\nargs = { sid = "\'0007\'" }'
STOP = 'call = "hero_proc/jobs/job_stop"\nargs = { sid = "\'0007\'" }'
LIST = step("list", "call", 'call = "hero_proc/jobs/job_list"\nargs = { filter = "{}" }')

# What it is about, and the document as tomlflow.
DOCS = {
    "version": doc(LIST, "dsl_version = 7"),
    "id of a step": doc(step("Bad Id", "call", GET) + step("in", "call", GET)),
    "key of another kind": doc(step("a", "call", GET + '\nexpr = "1"\nmax_items = 3')),
    "input without a type": doc('[[inputs]]\nname = "x"\nrequired = true\n' + step("a", "transform", 'expr = "1"')),
    "input not declared": doc(step("a", "transform", 'expr = "in.thing"') + step("b", "call", 'call = "hero_proc/jobs/job_get"\nargs = { sid = "in.sidd" }')),
    "input almost right": doc(given("job_name") + step("a", "transform", 'expr = "in.job_name + in.job_nam"')),
    "input not used": doc(given("spare") + step("a", "call", GET)),
    "loose limits": doc("[limits]\nmax_parallel = 100000\nmax_foreach_items = 900000000\nrun_timeout_ms = 99999999999\n" + LIST),
    "too many items": doc(step("a", "foreach", 'expr = "[1, 2]"\nbody = "nothing"\nmax_items = 4000000000')),
    "loop without an end": doc(step("a", "loop", 'body = "sub"\nuntil = "true"') + '[[subflows]]\nname = "sub"\n[[subflows.steps]]\nid = "s"\nkind = "call"\n' + GET),
    "loop too long": doc(step("a", "loop", 'body = "sub"\nuntil = "true"\nmax_items = 4000000000') + '[[subflows]]\nname = "sub"\n[[subflows.steps]]\nid = "s"\nkind = "call"\n' + GET),
    "retry": doc(step("a", "call", STOP + "\nretry = { max_attempts = 5, delay_ms = 1, backoff = false, max_delay_ms = 0 }") + step("b", "call", GET + "\nretry = { max_attempts = 50, delay_ms = 1, backoff = false, max_delay_ms = 0 }")),
    "key without a place": doc(step("a", "call", STOP + "\nkey = \"'k'\"")),
    "two at once": doc(step("a", "call", STOP) + step("b", "call", GET)),
    "wrong step": doc(LIST + step("b", "transform", 'expr = "size(lst)"') + step("c", "transform", 'expr = "has(err.lisst)"')),
    "wrong method": doc(step("a", "call", 'call = "hero_proc/jobs/job_gett"\nargs = { sid = "\'1\'" }')),
    "wrong node": doc(step("a", "call", GET + '\nnode = "nowhere"')),
    "wrong node of the flow": doc(step("a", "call", GET), 'node = "nowhere"'),
    "wrong argument": doc(step("a", "call", 'call = "hero_proc/jobs/job_get"\nargs = { sid = "\'1\'", nothing = "1" }')),
    "argument left out": doc(given("sid") + step("a", "call", 'call = "hero_proc/jobs/job_get"')),
    "argument of a flow": doc(given("sid") + step("a", "flow", 'body = "sub"\nargs = { other = "1" }') + '[[subflows]]\nname = "sub"\n[[subflows.inputs]]\nname = "sid"\ntype = "string"\nrequired = true\n[[subflows.steps]]\nid = "s"\nkind = "call"\ncall = "hero_proc/jobs/job_get"\nargs = { sid = "in.sid" }'),
    # A type that is wider than what is asked for, and a value that can be left out.
    "input too wide": doc(given("n", "int") + step("b", "call", 'call = "hero_router/vault/vault_contents"\nargs = { vid = "in.n" }')),
    "field that can be left out": doc(step("a", "call", GET) + step("b", "call", 'call = "hero_proc/jobs/job_get"\nargs = { sid = "a.run_sid" }') + step("b_ok", "transform", 'expr = "1"')),
    "input of two types": doc(step("a", "call", 'call = "hero_proc/jobs/job_get"\nargs = { sid = "in.x" }') + step("b", "call", 'call = "hero_reflex/logging/log_get"\nargs = { seq = "in.x" }')),
    "may be absent": doc(LIST + step("b", "call", 'call = "hero_proc/jobs/job_get"\nargs = { sid = "list[0].sid" }')),
    "any text for a number": doc(given("n", "int") + step("b", "call", 'call = "hero_proc/jobs/job_get"\nargs = { sid = "in.n" }')),
    "record not complete": doc(step("a", "call", 'call = "hero_proc/jobs/job_create"\nargs = { spec = "{}", job = "{}", req = "{}" }') + step("b", "call", 'call = "hero_proc/jobs/job_set"\nargs = { data = "{}" }')),
    "in a flow inside": doc(step("a", "flow", 'body = "sub"') + '[[subflows]]\nname = "sub"\n[[subflows.inputs]]\nname = "spare"\ntype = "string"\nrequired = false\n[[subflows.steps]]\nid = "s"\nkind = "call"\n' + GET + "\nnothing_like_it = 1"),
}
