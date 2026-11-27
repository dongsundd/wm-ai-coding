"""Dependency command adapter."""
import argparse
import json
from pathlib import Path
from ..integrations.dependencies import inspect_dependencies


def add_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--install", action="store_true", help="globally install only missing MCP packages")
    parser.add_argument("--project", type=Path, help="check a project's local CodeGraph index")
    parser.add_argument("--init-project", action="store_true", help="initialize a missing project index")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    parser.add_argument('--plan', type=Path, help='inspect typed check preconditions without executing checks or MCP probes')


def _execute(args: argparse.Namespace) -> int:
    if args.plan:
        if args.install or args.init_project:
            raise ValueError('plan preflight cannot install dependencies or initialize projects')
        from ..evidence.runs import load_plan
        from ..integrations.preconditions import inspect_preconditions
        repo = (args.project or getattr(args, 'repo', None) or Path.cwd()).resolve()
        plan = (repo / args.plan).resolve()
        if plan.name != 'verification-plan.json':
            raise ValueError('plan preflight needs verification-plan.json')
        results = {check['id']: inspect_preconditions(repo, check.get('preflight', [])) for check in load_plan(plan.parent)}
        payload = {'ok': all(result['ready'] for result in results.values()), 'preconditions': results,
                   'checks': [{'name': name, 'available': value['ready'], 'detail': 'ready' if value['ready'] else 'preconditions missing'} for name, value in results.items()],
                   'install_results': []}
    else:
        payload = inspect_dependencies(install=args.install, project=args.project, initialize_project=args.init_project)
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for check in payload["checks"]:
            print(f"{'OK' if check['available'] else 'MISSING'} {check['name']}: {check['detail']}")
        for result in payload["install_results"]:
            print(f"{'INSTALLED' if result['available'] else 'FAILED'} {result['name']}: {result['detail']}")
    return 0 if payload["ok"] else 1


def run(args: argparse.Namespace) -> int:
    try:
        return _execute(args)
    except (OSError, ValueError) as exc:
        print(json.dumps({'ok': False, 'error': str(exc)}))
        return 4


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="wm preflight", description="Check wm-ai-coding dependencies")
    add_arguments(parser)
    return run(parser.parse_args(argv))
