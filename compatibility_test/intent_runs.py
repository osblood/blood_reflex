#!/usr/bin/env python3
"""Runs of the generator of intents, over a small checkout made here: nothing of the real ones is written.
Without arguments no model answers and nothing is paid. With `--paid` a model writes the sentences of one small domain."""
import json, os, shutil, sys, time
import service

code = service.data / "test_code"
root = code / "test_notes/crates/test_notes_server"
os.environ["PATH_CODE"] = str(code)
MANIFEST = """name = "test_notes"
display = "Test notes"
description = "A repo of a test"
status = "ok"

[[services]]
name = "test_notes_server"
path = "crates/test_notes_server"
description = "Keeps short notes. Holds notes for a team."
purpose = ["rpc"]

[[services.sockets]]
name = "rpc"
protocol = ["openrpc"]
"""
NOTES = """service NoteService {
  version: "0.1.0"
  description: "Short notes that a person writes down and searches."
  note_add(text: str) -> str  # Store a note
  note_count() -> u32  # How many notes there are
}
"""
bad = 0


def good(what, ok, seen=""):
    global bad
    print("good   " if ok else "BAD    ", what, "" if ok else f"\n        {str(seen)[:1500]}")
    bad += not ok


def ask(method, params):
    return service.call(service.NAME, "intent_gen", method, params)


def until_over(sid, most=600):
    for _ in range(most * 5):
        p = ask("intent_progress", {"run_sid": sid})
        if p.get("done"):
            return p
        time.sleep(0.2)
    return p


def make():
    shutil.rmtree(code, ignore_errors=True)
    (root / "src").mkdir(parents=True)
    (root / "oschema/notes").mkdir(parents=True)
    (code / "test_notes/hero_repo.toml").write_text(MANIFEST)
    (root / "src/lib.rs").write_text('herolib_macros::openrpc_api!(spec = "oschema");\n')
    (root / "oschema/notes/notes.oschema").write_text(NOTES)


def free():
    scope = {"repos": ["test_notes"]}
    s = ask("intent_status", {"req": scope})
    good("the made-up checkout is seen", s.get("missing") == 1, s)
    for why, req in [("name the repos to cover", {"scope": {}}), ("reset already ends", {"scope": scope, "reset": True, "refine": True})]:
        r = ask("intent_generate", {"req": req})
        good(f"refused: {why}", why in str(r.get("error")), r)
    run = ask("intent_generate", {"req": {"scope": scope, "model": "test_no_such_model", "escalate_model": "test_no_such_model", "no_embed": True}})
    good("a run begins", run.get("status") == "running" and run.get("pass") == "plan" and run.get("mode") == "generate", run)
    p = until_over(run["sid"], 60)
    r = p["run"]
    good("without a model it fails, and nothing is written", r["status"] == "failed" and r["written"] == 0 and r["failed"] == 2 and r["finished_at"], p)
    good("its error", r["error"] == "2 domain(s) or module(s) not written", r)
    page = ask("intent_log", {"req": {"run_sid": run["sid"], "after": 2, "limit": 3}})
    full = ask("intent_log", {"req": {"run_sid": run["sid"]}})
    good("the log in pages", page["lines"] == full["lines"][2:5] and page["next"] == 5 and not page["done"] and full["done"] and len(full["lines"]) == r["log_lines"], page)
    good("the log says how it went", "walking test_notes" in full["lines"][1] and "no model of" not in full["lines"][0] and "run failed: 0 file(s) written, 2 failed" in full["lines"][-1], full)
    print("\n".join("          " + l[:200] for l in full["lines"]))
    good("nothing goes on", ask("intent_active", {}) == [])
    good("a run that is over stays as it is", ask("intent_cancel", {"run_sid": run["sid"]}) == r)


def paid():
    one = {"scope": {"repos": ["test_notes"], "domain": "notes"}}
    run = ask("intent_generate", {"req": one})
    active = ask("intent_active", {})
    good("one is active", [a["sid"] for a in active] == [run["sid"]], active)
    again = ask("intent_generate", {"req": one})
    good("a second one is refused", "is still running" in str(again.get("error")), again)
    p = until_over(run["sid"])
    good("a model writes the file of a domain", p["run"]["status"] == "succeeded" and p["run"]["written"] == 1 and p["run"]["calls"] > 0, p)
    print("\n".join("          " + l[:220] for l in ask("intent_log", {"req": {"run_sid": run["sid"]}})["lines"]))
    s = ask("intent_status", {"req": {"repos": ["test_notes"]}})
    good("it is fresh now", s["fresh"] == 1 and s["missing"] == 0, s)
    good("and it is right", ask("intent_check", {"req": one["scope"]}).get("ok"), s)
    print((root / "oschema/notes/intent.otoml").read_text()[:1500])
    p = until_over(ask("intent_generate", {"req": one})["sid"])
    good("nothing is left to do", p["run"]["summary"] == "everything is fresh — nothing to generate" and p["run"]["calls"] == 0, p)
    i = ask("intent_index", {})
    if "ai_embed" in str(i.get("error")):
        print("skipped the vectors: no embedder runs here")
        return stops(one)
    good("the vectors are there already", i == {"scopes": 2, "current": 2, "rebuilt": 0, "removed": 0, "embedded": 0}, i)
    q = ask("intent_quality", {"req": {}})
    good("the quality", isinstance(q, str) and "TOTAL" in q, q)
    print(q)
    stops(one)


def stops(one):
    run = ask("intent_generate", {"req": {**one, "force": True}})
    time.sleep(1.5)
    ask("intent_cancel", {"run_sid": run["sid"]})
    before = time.time()
    p = until_over(run["sid"], 20)
    good("a cancelled run ends at once", p["run"]["status"] == "cancelled" and time.time() - before < 5, p)
    good("the file stays", ask("intent_status", {"req": {"repos": ["test_notes"]}})["fresh"] == 1)
    run = ask("intent_generate", {"req": {**one, "force": True}})
    time.sleep(1)
    service.crash()
    p = until_over(run["sid"], 20)
    good("a run that was cut off is marked at the next start", p["run"]["status"] == "interrupted", p)


try:
    make()
    with service.running():
        free()
        if "--paid" in sys.argv:
            paid()
finally:
    shutil.rmtree(code, ignore_errors=True)
    shutil.rmtree(service.data / "intent_gen", ignore_errors=True)
print("all good" if not bad else f"{bad} BAD")
sys.exit(bad > 0)
