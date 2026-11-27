"""Stdlib-only startup inspection and explicitly unverified fallback evidence."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
from uuid import uuid4


def launcher_for(repo: Path, root: Path, *, module_dir: Path | None = None) -> dict:
    workdir = module_dir.resolve() if module_dir else root.resolve() / 'scripts'
    if not (workdir / 'wm_ai_coding/__main__.py').is_file():
        raise FileNotFoundError(f'WM plugin module missing: {workdir}')
    launcher = {'python': str(Path(sys.executable).resolve()), 'module': 'wm_ai_coding',
                'workdir': str(workdir), 'repo': str(repo.resolve())}
    launcher['argv_prefix'] = [launcher['python'], '-m', launcher['module'], '--repo', launcher['repo']]
    return launcher


def inspect_startup(repo: Path, *, root: Path | None = None) -> dict:
    # The module's own installed/source location is authoritative; do not search
    # guessed cache versions, PATH console aliases or another project.
    explicit_root = root is not None
    root = (root or Path(__file__).resolve().parents[3]).resolve()
    module_dir = root / 'scripts'
    workflow = root / 'skills/using-e2e/config/workflow.yaml'
    registry = root / 'skills/registry.yaml'
    distribution = 'plugin_bundle'
    if not explicit_root and not (module_dir / 'wm_ai_coding/__main__.py').is_file():
        distribution = 'wheel'
        module_dir = Path(__file__).resolve().parents[2]
        workflow = Path(sys.prefix) / 'share/wm-ai-coding/workflow.yaml'
        registry = Path(sys.prefix) / 'share/wm-ai-coding/registry.yaml'
    checks = [{'id': 'python', 'available': sys.version_info >= (3, 11)},
              {'id': 'pyyaml', 'available': importlib.util.find_spec('yaml') is not None},
              {'id': 'project', 'available': repo.is_dir()}]
    for name, path in [('module', module_dir / 'wm_ai_coding/__main__.py'),
                       ('workflow', workflow), ('registry', registry)]:
        checks.append({'id': name, 'available': path.is_file()})
    ready = all(check['available'] for check in checks)
    return {'ready': ready, 'mode': 'managed_available' if ready else 'degraded',
            'plugin_root': str(root) if distribution == 'plugin_bundle' else None,
            'distribution': distribution, 'repo': str(repo.resolve()), 'checks': checks,
            'launcher': launcher_for(repo, root, module_dir=module_dir) if ready else None,
            'hook_activation': 'unverified', 'formal_acceptance': False,
            'next': 'run brief; select the matching change' if ready else
                    'repair the reported dependency or record authorized scoped degraded work',
            'limits': ['startup readiness does not prove hook activation or change acceptance',
                       'degraded records cannot advance gates, approve design or create task receipts']}


def _digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def _scopes(repo: Path, scope: list[str]) -> list[str]:
    if not scope or not all(isinstance(value, str) and value.strip() for value in scope):
        raise ValueError('degraded work needs explicit repository-relative scope')
    result = []
    for value in scope:
        path = (repo / value).resolve()
        if Path(value).is_absolute() or not path.is_relative_to(repo):
            raise ValueError('degraded scope escapes repository')
        relative = path.relative_to(repo)
        if relative.parts and relative.parts[0] in {'.git', '.wm'}:
            raise ValueError('runtime and Git state are not implementation scopes')
        result.append(relative.as_posix())
    return sorted(set(result))


def _inventory(repo: Path, scopes: list[str]) -> dict[str, str]:
    result = {}
    excluded = {'.git', '.wm', '__pycache__', '.venv', 'node_modules', 'target', 'build', 'dist'}
    for scope in scopes:
        root = repo / scope
        paths = [root] if root.is_file() or root.is_symlink() else root.rglob('*')
        for path in paths:
            relative = path.relative_to(repo)
            if any(part in excluded for part in relative.parts):
                continue
            if path.is_symlink():
                content = ('symlink:' + os.readlink(path)).encode()
            elif path.is_file():
                content = path.read_bytes()
            else:
                continue
            result[relative.as_posix()] = hashlib.sha256(content).hexdigest()
    return dict(sorted(result.items()))


def record_degraded(repo: Path, *, reason: str, authorization: str, scope: list[str]) -> dict:
    repo = repo.resolve()
    if not repo.is_dir() or not reason.strip() or not authorization.strip():
        raise ValueError('degraded work needs an existing project, reason and existing authorization reference')
    scope = _scopes(repo, scope)
    record = {'schema_version': 1, 'id': uuid4().hex, 'mode': 'degraded',
              'repo': str(repo), 'reason': reason, 'authorization_reference': authorization,
              'scope': scope, 'baseline': _inventory(repo, scope),
              'created_at': datetime.now(timezone.utc).isoformat(),
              'formal_acceptance': False, 'trust': 'host asserted, not authenticated'}
    record['digest'] = _digest(record)
    directory = repo / '.wm/degraded'
    if not directory.resolve().is_relative_to(repo):
        raise ValueError('degraded record directory escapes repository')
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / (record['id'] + '.json')
    with path.open('x', encoding='utf-8') as stream:
        json.dump(record, stream, indent=2, ensure_ascii=False)
    return {**record, 'record_path': str(path)}


def reconcile_degraded(repo: Path, record_path: Path) -> dict:
    repo = repo.resolve()
    path = (repo / record_path).resolve()
    if not path.is_relative_to(repo / '.wm/degraded') or path.stat().st_size > 4 * 1024 * 1024:
        raise ValueError('recovery needs a bounded degraded record from this repository')
    record = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(record, dict):
        raise ValueError('invalid degraded record')
    claimed = record.pop('digest', None)
    if (claimed != _digest(record) or record.get('schema_version') != 1
            or record.get('repo') != str(repo) or record.get('formal_acceptance') is not False
            or record.get('mode') != 'degraded' or not isinstance(record.get('baseline'), dict)):
        raise ValueError('invalid or changed degraded record; cannot import acceptance')
    scopes = _scopes(repo, record.get('scope', []))
    current = _inventory(repo, scopes)
    changed = sorted(key for key in set(record['baseline']) | set(current)
                     if record['baseline'].get(key) != current.get(key))
    return {'record_id': record['id'], 'scope': scopes, 'changed_files': changed,
            'authorization_reference': record['authorization_reference'], 'formal_acceptance': False,
            'next': ['select the change matching this scope', 'reconcile planning with the current changes',
                     'enter the earliest incomplete gate', 'rerun declared checks under a current handoff'],
            'limits': ['no stage, task receipt, approval or verification state was changed',
                       'only declared scopes were inventoried; this is not a full workspace audit']}
