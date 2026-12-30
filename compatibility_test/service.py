"""The two services of a comparison, and calls to them. Neither is the one that runs here.

`NAME`: `target/hreflex` as test_blood_reflex, with a new database.
`RUST`: the Rust program as test_hero_reflex_rust. It starts at the first question to it. It can only be called hero_reflex and only
use the folders of that, so it runs with other folders put in their places (bwrap): it sees its usual paths, and we see its
sockets as sockets/local/test_hero_reflex_rust and its files in var/test_blood_reflex/rust.
`LIVE`: the hero_reflex of this Hero, whichever program that is. Only read.
"""
import atexit, contextlib, fcntl, json, os, pathlib, shutil, signal, sqlite3, subprocess, sys, threading, time

repo = pathlib.Path(__file__).resolve().parent.parent
home = pathlib.Path.home()
LIVE = "hero_reflex"
RUST = "test_hero_reflex_rust"
NAME = "test_blood_reflex"
data = home / f"hero/var/{NAME}"
var = home / "hero/var"
rust_files = data / "rust"
kept = var / "hero_reflex_rust"
socket = home / f"hero/var/sockets/local/{NAME}/rpc_bin.sock"
caller = repo.parent / "blood_router/target/hrouter"


def plain(text):
    """Both services under the one name that they should have."""
    return text.replace(NAME, LIVE).replace(RUST, LIVE)


def call(service, domain, method, params):
    """The answer, or {"error": …}. The names of the two test services read as hero_reflex: folders have them in them."""
    if service == RUST:
        rust()
    r = subprocess.run([caller, "call", service, domain, method, json.dumps(params)], capture_output=True, text=True, timeout=60)
    if r.returncode:
        return {"error": plain(r.stderr.strip())}
    return json.loads(plain(r.stdout))


rust_server, rust_lock, real_files = None, threading.RLock(), False


def rust_program():
    """The release build when there is one: HERO_REFLEX_RUST, or what was kept when this service took its place."""
    for p in [os.environ.get("HERO_REFLEX_RUST"), kept / "hero_reflex_release", kept / "hero_reflex"]:
        if p and pathlib.Path(p).exists():
            return p
    sys.exit(f"no Rust program: build one in ../hero_reflex and put it at {kept}/hero_reflex_release")


def copy_live(to):
    """All files of the running service, laid out as ~/hero/var. Not when a copy of it would do work a second time."""
    busy = {"flow_name": "", "status": ["queued", "running", "cancelling"], "since": 0, "limit": 50, "offset": 0}
    for _ in range(60):
        waits = [call(LIVE, "schedule", "schedule_list_full", {}), call(LIVE, "eventmgt", "trigger_list_full", {}), call(LIVE, "run", "run_query", {"req": busy})]
        if waits == [[], [], []]:
            break
        time.sleep(1)
    else:
        sys.exit("not now: the running service has schedules, triggers or runs that go on, and a copy of it would do them too")
    copy_files(var, to)


def copy_files(source, to):
    shutil.rmtree(to, ignore_errors=True)
    for f in ["osis/hero_reflex.sqlite", "osis/hero_logger.sqlite", *[f"hero_logger/days/{p.name}" for p in (source / "hero_logger/days").glob("*.sqlite")]]:
        (to / f).parent.mkdir(parents=True, exist_ok=True)
        with contextlib.closing(sqlite3.connect(f"file:{source / f}?mode=ro", uri=True)) as a, contextlib.closing(sqlite3.connect(to / f)) as b:
            a.backup(b)
    shutil.copytree(source / LIVE, to / LIVE, ignore=shutil.ignore_patterns("*.sock"))


def rust():
    """Starts the Rust service when it does not run yet: on nothing, or on a copy of the live files when `real_files` is set."""
    global rust_server
    with rust_lock:
        if rust_server:
            return
        program = rust_program()
        locked()
        left_over()
        shutil.rmtree(rust_files, ignore_errors=True)
        if real_files:
            copy_live(rust_files)
            # Rust sweeps old runs when it starts, this service an hour later: then one of them would miss some.
            limits = rust_files / LIVE / "limits.json"
            limits.write_text(json.dumps({**json.loads(limits.read_text()), "history_keep_hours": 87600}))
        sockets = var / "sockets/local"
        places = {rust_files / "osis": var / "osis", rust_files / LIVE: var / LIVE, rust_files / "hero_logger": var / "hero_logger",
                  rust_files / "profiles": home / f"hero/cfg/{LIVE}_ai_profiles", sockets / RUST: sockets / LIVE, sockets / f"{RUST}_log": sockets / "hero_logger"}
        binds = []
        for ours, theirs in places.items():
            ours.mkdir(parents=True, exist_ok=True)
            theirs.mkdir(parents=True, exist_ok=True)
            binds += ["--bind", ours, theirs]
        rust_server = subprocess.Popen(["bwrap", "--dev-bind", "/", "/", *binds, program, "--server"], stdout=open(data / "rust.log", "w"), stderr=subprocess.STDOUT, start_new_session=True)
        (data / "rust.pid").write_text(str(rust_server.pid))
        atexit.register(rust_down)
        for _ in range(300):
            if rust_server.poll() is not None or ((sockets / RUST / "rpc_bin.sock").exists() and call(RUST, "system", "system_ping", {}) == "pong"):
                break
            time.sleep(0.1)
        if rust_server.poll() is not None or call(RUST, "system", "system_ping", {}) != "pong":
            sys.exit(f"the Rust service does not start: see {data}/rust.log")


def left_over():
    """One of a comparison that was killed itself still runs: the lock is ours, so nobody uses it."""
    with contextlib.suppress(OSError, ValueError):
        pid = int((data / "rust.pid").read_text())
        if b"bwrap" in pathlib.Path(f"/proc/{pid}/cmdline").read_bytes():
            os.killpg(pid, signal.SIGKILL)


def rust_down():
    global rust_server
    if rust_server:
        # bwrap and the program in it.
        with contextlib.suppress(ProcessLookupError):
            os.killpg(rust_server.pid, signal.SIGTERM)
        with contextlib.suppress(subprocess.TimeoutExpired):
            rust_server.wait(20)
        rust_server = None
    (data / "rust.pid").unlink(missing_ok=True)
    for f in [rust_files, var / f"sockets/local/{RUST}", var / f"sockets/local/{RUST}_log"]:
        shutil.rmtree(f, ignore_errors=True)


the_lock = None


def locked():
    """One comparison at a time: there is one name for each, so one socket. It stays ours until this program ends."""
    global the_lock
    if the_lock:
        return
    data.mkdir(parents=True, exist_ok=True)
    the_lock = open(data / "lock", "w")
    for left in range(90, -1, -1):
        try:
            return fcntl.flock(the_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            if not left:
                sys.exit(f"{NAME} is in use by another test")
            time.sleep(1)


server, base = None, None


def start():
    """Starts the service on `base` and waits until it answers."""
    global server
    log = open(data / "compare.log", "a")
    server = subprocess.Popen([os.environ.get("HREFLEX") or repo / "target/hreflex", "--server", NAME, base], stdout=log, stderr=log)
    for _ in range(200):
        if server.poll() is not None or (socket.exists() and call(NAME, "system", "system_ping", {}) == "pong"):
            break
        time.sleep(0.05)
    if server.poll() is not None or not socket.exists():
        sys.exit(f"it does not start: see {data}/compare.log")


def crash():
    """Stops it as a power cut does, and starts it again."""
    server.kill()
    server.wait(20)
    start()


@contextlib.contextmanager
def running():
    global base
    if not caller.exists():
        sys.exit(f"{caller} is not there: make build in blood_router")
    data.mkdir(parents=True, exist_ok=True)
    locked()
    base = own = data / f"compare_{os.getpid()}.sqlite"
    (data / "compare.log").write_text("")
    try:
        start()
        yield NAME
    finally:
        if server:
            server.terminate()
            server.wait(20)
        shutil.rmtree(home / f"hero/cfg/{NAME}_ai_profiles", ignore_errors=True)
        shutil.rmtree(str(own).removesuffix(".sqlite") + "_log", ignore_errors=True)
        shutil.rmtree(data / "runs", ignore_errors=True)
        for f in [*data.glob(own.name + "*"), data / "limits.json", data / "plan_reuse.json"]:
            f.unlink(missing_ok=True)
