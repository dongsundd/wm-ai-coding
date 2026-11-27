"""Bounded recovery context and read-only environment diagnostics."""
from __future__ import annotations

import json
import shutil
import sys
from .paths import plugin_root

from wm_ai_coding.integrations.hooks import CAPABILITIES
from wm_ai_coding.infrastructure.identity import VERSION, verify_bundle
from wm_ai_coding.infrastructure.registry import validate_registry


def brief(machine, change=None, *, limit=2048) -> dict:
    state = machine.status(); name = change or state.get("active_change")
    if not name or name not in state["changes"]:
        return {"controller": "using-e2e", "next": "select or create a change"}
    item = state["changes"][name]
    result = {"controller": "using-e2e", "change": name[:120], "stage": item["stage"], "status": item["status"],
              "task": (item.get("current_task") or {}).get("id"), "missing_gates": item.get("missing_gates", [])[:12],
              "handoff": (item.get("last_handoff") or {}).get("id"),
              "next": "recovery --change " + name[:120], "integrity": (item.get("integrity") or {}).get("status")}
    others = sorted(
        ({"name": other_name[:120], "stage": other["stage"], "status": other["status"]}
         for other_name, other in state["changes"].items()
         if other_name != name and other.get("status") != "archived"),
        key=lambda other: other["name"],
    )
    result["other_open_changes"] = others[:6]
    result["other_open_changes_omitted"] = max(0, len(others) - 6)
    while result["other_open_changes"] and len(json.dumps(result).encode()) > limit:
        result["other_open_changes"].pop()
        result["other_open_changes_omitted"] += 1
    if len(json.dumps(result).encode()) > limit:
        return {"controller": "using-e2e", "next": "recovery (brief exceeds budget)"}
    return result


def doctor(machine) -> dict:
    root = plugin_root()
    findings = []
    try:
        validation = machine.validate(); findings.extend(validation["findings"])
    except (OSError, ValueError, RuntimeError) as exc:
        findings.append(str(exc))
    if (root / "skills/registry.yaml").is_file():
        findings.extend(validate_registry(root))
    release = verify_bundle(root)
    if not release["valid"]:
        findings.append("release bundle missing or changed; rebuild before distribution")
    tools = {name: shutil.which(name) or shutil.which(name + ".cmd") for name in ("codegraph", "playwright-mcp")}
    return {"valid": not findings, "version": VERSION, "python": sys.version, "release": release,
            "tools": tools, "capabilities": CAPABILITIES, "findings": findings,
            "limitations": ["PATH detection is not an MCP handshake", "missing historical archives are not reconstructed"]}
