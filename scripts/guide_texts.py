#!/usr/bin/env python3
"""Writes server/guide_texts.blood from server/guide: the texts that agents read."""
import pathlib

server = pathlib.Path(__file__).resolve().parent.parent / "server"


def text(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$").replace("\n", "\\n").replace("\t", "\\t") + '"'


names = {"LOOP": "01_agent_loop.md", "TOOLS": "02_mcp_tools.md", "FORMAT": "03_format.txt"}
(server / "guide_texts.blood").write_text(
    "/// The texts that agents read. Written by scripts/guide_texts.py from server/guide: do not edit.\nnamespace reflex.system\n"
    + "".join(f"\npriv const {n}: str = {text((server / 'guide' / f).read_text())}\n" for n, f in names.items())
)

schemas = server.parent / "services/hero_reflex/oschemas/define"
schema = "\n".join((schemas / f).read_text() for f in ("00_common.oschema", "20_steps.oschema", "30_flow.oschema"))
(server / "define_schema.blood").write_text(
    "/// The schema of a flow, for who writes one. Written by scripts/guide_texts.py from services/hero_reflex/oschemas/define: do not edit.\n"
    f"namespace reflex.define\n\npriv const SCHEMA: str = {text(schema)}\n"
)
