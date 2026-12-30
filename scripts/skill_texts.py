#!/usr/bin/env python3
"""Writes server/skill_texts.blood from skills/: the skills that go in the program. Blood cannot take a file in itself."""
import pathlib, tomllib

root = pathlib.Path(__file__).resolve().parent.parent


def text(s):
    out = s.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$").replace("\n", "\\n").replace("\t", "\\t").replace("\r", "\\r")
    return f'"{out}"'


def texts(xs):
    return "[" + ", ".join(text(x) for x in xs) + "]"


rows = []
for md in sorted((root / "skills").rglob("*.md"), key=lambda p: p.stem):
    if md.parent.name != md.stem:
        continue
    toml = md.with_suffix(".toml")
    meta = tomllib.loads(toml.read_text()) if toml.exists() else {}
    lists = ", ".join(f"{k}: {texts(meta.get(k, []))}" for k in ("tags", "technology", "links", "purposes"))
    rows.append(
        f"        SkillDoc {{ name: {text(md.stem)}, category: {text(md.parent.parent.name)}, description: {text(meta.get('description', ''))}, {lists},\n"
        f"            body: {text(md.read_text())}, source: .Embedded, origin_path: \"\" }},"
    )
(root / "server/skill_texts.blood").write_text(
    "/// The skills that are in the program. Written by scripts/skill_texts.py from skills/: do not edit.\n"
    "namespace reflex.skills\n\n/// By name.\npriv fn embedded() -> Vec<SkillDoc> {\n    [\n" + "\n".join(rows) + "\n    ]\n}\n"
)
