#!/usr/bin/env python3
"""Writes server/persona_texts.blood from persona/: what the models are told about our services, and the prompts.
Blood cannot take a file in itself."""
import pathlib

root = pathlib.Path(__file__).resolve().parent.parent


def text(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$").replace("\n", "\\n").replace("\t", "\\t") + '"'


out = "/// Our services, the personas and the prompts. Written by scripts/persona_texts.py from persona/: do not edit.\nnamespace reflex.compose\n"
for name in ("select", "select_system", "draft", "verify", "hflow"):
    out += f"\npriv const PROMPT_{name.upper()}: str = {text((root / 'persona/prompts' / (name + '.md')).read_text().strip())}\n"
out += "\n/// The pages of a folder of persona/meta: name and text, by name.\npub fn pages_in(folder: str) -> Vec<(str, str)> {\n    match folder {\n"
for folder in ("all", "persona", "domain_instructions", "service_system_instructions"):
    out += f'        "{folder}" => [\n'
    for f in sorted((root / "persona/meta" / folder).glob("*.md"), key=lambda p: p.stem):
        out += f"            ({text(f.stem)}, {text(f.read_text())}),\n"
    out += "        ].to_vec(),\n"
out += "        _ => [],\n    }\n}\n"
(root / "server/persona_texts.blood").write_text(out)
