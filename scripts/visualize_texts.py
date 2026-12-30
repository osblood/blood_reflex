#!/usr/bin/env python3
"""Writes server/visualize_texts.blood from the prompt of the page of a run, server/visualize/prompt.md.

With a folder as argument, that text is first taken from there: the crates of hero_reflex.
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
HERE = ROOT / "server" / "visualize" / "prompt.md"


def quoted(s):
    s = s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\t", "\\t").replace("$", "\\$")
    return '"' + s + '"'


if len(sys.argv) > 1:
    HERE.parent.mkdir(parents=True, exist_ok=True)
    HERE.write_text((pathlib.Path(sys.argv[1]) / "hero_reflex_server/src/visualize/prompt.md").read_text())
(ROOT / "server" / "visualize_texts.blood").write_text(
    "/// What the model is asked for the page of a run. Written by scripts/visualize_texts.py from server/visualize: do not edit.\n"
    "namespace reflex.run\n\npriv const PAGE_PROMPT: str = " + quoted(HERE.read_text()) + "\n"
)
