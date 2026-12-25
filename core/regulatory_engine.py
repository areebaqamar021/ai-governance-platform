"""Regulatory mapping: system characteristics -> requirements. Rule-based and fully traceable."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HIGH_STAKES = {"recruitment", "finance"}


def load_mappings() -> list[dict]:
    return json.loads((ROOT / "data" / "regulatory" / "mappings.json").read_text())


def system_tags(system: dict) -> set[str]:
    tags = {f"industry:{system.get('industry')}"}
    geo = (system.get("geography") or "")
    if any(k in geo.upper() for k in ("EU", "EUROPE", "GERMANY", "FRANCE", "IRELAND", "SPAIN", "ITALY", "NETHERLANDS")):
        tags.add("eu")
    if system.get("uses_personal_data"):
        tags.add("personal_data")
    if system.get("uses_profiling"):
        tags.add("profiling")
    if system.get("industry") in HIGH_STAKES:
        tags.add("high_risk_candidate")
    if system.get("human_involvement") == "Full automation":
        tags.add("solely_automated")
    return tags


def applies(mapping: dict, tags: set[str]) -> bool:
    if not set(mapping["requires"]) <= tags:
        return False
    any_ = mapping.get("requires_any") or []
    return (not any_) or bool(set(any_) & tags)


def map_system(system: dict) -> list[dict]:
    tags = system_tags(system)
    return [m for m in load_mappings() if applies(m, tags)]


def diff_mappings(before: dict, after: dict) -> list[dict]:
    old = {m["id"] for m in map_system(before)}
    return [m for m in map_system(after) if m["id"] not in old]
