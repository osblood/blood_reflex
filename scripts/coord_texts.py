#!/usr/bin/env python3
"""Writes server/coord_texts.blood from coordinator/: the prompts of the Coordinator, byte for byte those of the Rust service,
and the JSON schemas of its answers, with their keys in order as the Rust service sends them."""
import json
import pathlib

root = pathlib.Path(__file__).resolve().parent.parent


def quoted(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("$", "$$").replace("\n", "\\n").replace("\t", "\\t") + '"'


S, N, B = {"type": "string"}, {"type": "number"}, {"type": "boolean"}


def many(x):
    return {"type": "array", "items": x}


def one_of(*words):
    return {"type": "string", "enum": list(words)}


def thing(props, required=None):
    return {"type": "object", "properties": props} | ({"required": required} if required else {})


ANY = {"type": "object"}
TASK = thing({
    "id": S, "title": S, "prompt": S, "target_services": many(S), "depends_on": many(S),
    "inputs": many(thing({"name": S, "from_task": S, "from_output": S, "literal_cel": S}, ["name"])),
    "expected_outputs": many(S), "mutating": B, "needs_llm_gate": B, "checked_flow_hint": S, "acceptance_criteria": many(S),
}, ["id", "prompt"])
SCHEMAS = {
    "SCHEMA_PLAN": thing({
        "kind": one_of("plan", "need_detail"), "services": many(S), "skills": many(S), "query": S,
        "strategy": one_of("direct", "static_dag", "adaptive_waves", "hybrid"), "rationale": S, "top_flow_name": S,
        "acceptance_criteria": many(S), "final_outputs": many(thing({"name": S, "cel": S}, ["name", "cel"])), "tasks": many(TASK),
    }, ["kind"]),
    "SCHEMA_SPLIT": thing({"tasks": many(ANY)}, ["tasks"]),
    "SCHEMA_STITCH": thing({"hflow": S, "explanation": S}, ["hflow"]),
    "SCHEMA_GATE": thing({
        "action": one_of("continue_next_wave", "switch_to_static_suffix", "replan_downstream", "goal_satisfied", "abort"),
        "note": S, "rationale": S, "final_summary": S, "reason": S, "remaining_tasks": many(ANY), "new_tasks": many(ANY),
    }, ["action"]),
    "SCHEMA_VERDICT": thing({
        "action": one_of("pass", "revise_step", "replan", "escalate_pro", "fail"), "ok": B, "confidence": N | {"minimum": 0.0, "maximum": 1.0},
        "summary": S, "failed_task_id": S, "feedback": S, "criteria_met": many(S), "criteria_missed": many(S),
    }, ["action", "ok", "confidence", "summary"]),
}

out = "/// What the models are told by the Coordinator, and the shape of what they answer. Written by scripts/coord_texts.py from\n/// coordinator/: do not edit.\nnamespace reflex.coordinator\n"
for name in ["plan", "split", "stitch", "gate", "judge"]:
    out += f"\npriv const PROMPT_{name.upper()}: str = {quoted((root / 'coordinator' / (name + '.md')).read_text())}\n"
for name, schema in SCHEMAS.items():
    out += f"\npriv const {name}: str = {quoted(json.dumps(schema, sort_keys=True, separators=(',', ':')))}\n"
(root / "server/coord_texts.blood").write_text(out)
