"""Resolve hook context and return host protocol data without owning CLI streams."""
from __future__ import annotations

import json
from pathlib import Path

from ..infrastructure.paths import plugin_root, workflow_path
from wm_ai_coding.infrastructure.workflow import load_workflow
from wm_ai_coding.lifecycle.machine import StateMachine
from wm_ai_coding.integrations.hooks import handle_hook, decision


def dispatch(host: str, event: str, payload: dict, *, repo: Path | None = None) -> dict:
    if not isinstance(payload, dict):
        raise ValueError("hook payload must be a JSON object")
    cwd = Path(payload.get("cwd", Path.cwd())).resolve()
    if repo is None:
        repo = next((p for p in (cwd, *cwd.parents) if (p / ".wm/state.json").is_file()), None)
    if repo is None:
        repo = cwd
        if event not in {"SessionStart", "UserPromptSubmit", "PreCompact", "PostCompact"}:
            return {}
        context = "WM: no initialized change; development work enters using-e2e."
        return _with_launch_context(event, context, repo) if host == "codex" else {"context": context}
    machine = StateMachine(Path(repo).resolve(), load_workflow(workflow_path()))
    result = handle_hook(machine, host, event, payload)
    if host == "codex" and event in {"SessionStart", "UserPromptSubmit", "PreCompact", "PostCompact"}:
        return _with_launch_context(event, result["hookSpecificOutput"]["additionalContext"], machine.repo)
    return result


def _with_launch_context(event: str, context: str, repo: Path) -> dict:
    from .bootstrap import launcher_for
    root = plugin_root()
    module_dir = root / 'scripts'
    if not (module_dir / 'wm_ai_coding/__main__.py').is_file() and root == Path(__file__).resolve().parents[3]:
        module_dir = Path(__file__).resolve().parents[2]  # installed wheel
    launch = launcher_for(repo, root, module_dir=module_dir)
    return {"hookSpecificOutput": {"hookEventName": event,
                                   "additionalContext": context + "\nWM absolute launcher: " + json.dumps(launch)}}


def failure(host: str, event: str, error: Exception) -> dict:
    message = f"WM hook error: {error}"
    return decision(host, False, message) if event in {"PreToolUse", "pre-tool-use"} else {"systemMessage": message}
