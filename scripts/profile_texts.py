#!/usr/bin/env python3
"""Writes server/ai_profile_texts.blood from server/profiles/*.toml: the AI profiles that go in the program."""
import pathlib

server = pathlib.Path(__file__).resolve().parent.parent / "server"


def text(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$").replace("\n", "\\n").replace("\t", "\\t") + '"'


rows = "".join(f"        ({text(f.stem)}, {text(f.read_text())}),\n" for f in sorted((server / "profiles").glob("*.toml")))
(server / "ai_profile_texts.blood").write_text(
    "/// The AI profiles that are in the program. Written by scripts/profile_texts.py from server/profiles: do not edit.\n"
    "namespace reflex.ai_profile\n\n/// By name: name and TOML.\npriv fn premade() -> Vec<(str, str)> {\n    [\n" + rows + "    ]\n}\n"
)
