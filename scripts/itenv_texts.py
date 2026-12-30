#!/usr/bin/env python3
"""Writes server/itenv_texts.blood from itenv/: the flow library that every itenv checkout calls. The files are byte for byte
those of the Rust service, crates/hero_reflex_itenv/lib. Blood cannot take a file in itself."""
import pathlib

repo = pathlib.Path(__file__).resolve().parent.parent


def text(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("$", "$$").replace("\n", "\\n").replace("\t", "\\t") + '"'


# In the order they are saved: a document is checked as it is saved, so it comes after every flow it calls.
ORDER = """job run hero desk door_group door_probe door_proxy hero_admins hero_find hero_health hero_host hero_install hero_join
hero_forget hero_order hero_order_release hero_secret hero_ssh_key proc router_current router_release""".split()
files = [f"{n}.hflow" for n in ORDER]
if sorted(files) != sorted(f.name for f in (repo / "itenv").glob("*.hflow")):
    raise SystemExit("itenv/ and the order in this script are not the same files")
rows = "".join(f"    LibDoc {{ file: \"{f}\", text: {text((repo / 'itenv' / f).read_text())} }},\n" for f in files)
(repo / "server/itenv_texts.blood").write_text(
    "/// The flow library of the itenv checkouts, in the order it is saved. Written by scripts/itenv_texts.py from itenv/: do not edit.\n"
    f"namespace reflex.itenv\n\npub const LIBRARY: [LibDoc; {len(files)}] = [\n{rows}]\n"
)
