"""The service under test: `target/hreflex` as test_blood_reflex with a new database, and calls to it and to the Rust one."""
import contextlib, fcntl, json, os, pathlib, shutil, subprocess, sys, time

repo = pathlib.Path(__file__).resolve().parent.parent
home = pathlib.Path.home()
RUST = "hero_reflex"
NAME = "test_blood_reflex"
data = home / f"hero/var/{NAME}"
socket = home / f"hero/var/sockets/local/{NAME}/rpc_bin.sock"
caller = repo.parent / "blood_router/target/hrouter"


def call(service, domain, method, params):
    """The answer, or {"error": …}. A name of the test service in it reads as that of the Rust one: folders have it in them."""
    r = subprocess.run([caller, "call", service, domain, method, json.dumps(params)], capture_output=True, text=True, timeout=60)
    if r.returncode:
        return {"error": r.stderr.strip().replace(NAME, RUST)}
    return json.loads(r.stdout.replace(NAME, RUST))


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
    # One at a time: there is one name, so one socket.
    lock = open(data / "lock", "w")
    # One at a time: another test may be at work.
    for left in range(90, -1, -1):
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except BlockingIOError:
            if not left:
                sys.exit(f"{NAME} is in use by another test")
            time.sleep(1)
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
