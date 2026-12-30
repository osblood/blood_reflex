#!/usr/bin/env python3
"""Writes server/cache_texts.blood and server/checked_texts.blood from cache/: the prompts of the cache, and the flows
that come with this service. They are byte for byte those of the Rust service. Blood cannot take a file in itself."""
import pathlib

root = pathlib.Path(__file__).resolve().parent.parent


def text(name):
    s = (root / "cache" / name).read_text()
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$").replace("\n", "\\n").replace("\t", "\\t") + '"'


(root / "server/cache_texts.blood").write_text(
    "/// What the models are told by the cache. Written by scripts/cache_texts.py from cache/: do not edit.\nnamespace reflex.cache\n"
    f"\npriv const PROMPT_MATCH: str = {text('match_extract.md')}\n\npriv const PROMPT_LEARN: str = {text('learn_args.md')}\n")
(root / "server/checked_texts.blood").write_text(
    "/// The flows that come with this service, and the prompt of the judge. Written by scripts/cache_texts.py from cache/: do not edit.\nnamespace reflex.define\n"
    f"\npriv const PROMPT_JUDGE: str = {text('judge.md')}\n\npriv const DEPLOY: str = {text('deploy_ai_model.hflow')}\n\npriv const DEPLOY_ENGINE: str = {text('deploy_ai_model_engine.hflow')}\n")
