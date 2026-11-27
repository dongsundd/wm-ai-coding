"""Startup diagnostics must work even when the workflow dependencies cannot load."""
import argparse
import json
from pathlib import Path

from ..integrations.bootstrap import inspect_startup, record_degraded, reconcile_degraded


def add_arguments(parser):
    parser.add_argument('--record-degraded', action='store_true')
    parser.add_argument('--reason', default='')
    parser.add_argument('--authorization', default='')
    parser.add_argument('--scope', nargs='+', default=[])
    parser.add_argument('--reconcile-degraded', type=Path)


def run(args):
    try:
        repo = (args.repo or Path.cwd()).resolve()
        if args.reconcile_degraded:
            if args.record_degraded:
                raise ValueError('recording and reconciling are separate operations')
            result = reconcile_degraded(repo, args.reconcile_degraded)
        else:
            result = inspect_startup(repo)
            if args.record_degraded:
                result['degraded_record'] = record_degraded(repo, reason=args.reason,
                    authorization=args.authorization, scope=args.scope)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result.get('ready', True) else 4
    except (OSError, ValueError) as exc:
        print(json.dumps({'ready': False, 'error': str(exc), 'formal_acceptance': False}))
        return 4


def from_entry(argv):
    parser = argparse.ArgumentParser(prog='wm')
    parser.add_argument('--repo', type=Path)
    commands = parser.add_subparsers(dest='command', required=True)
    add_arguments(commands.add_parser('bootstrap'))
    return run(parser.parse_args(argv))


def main(argv=None):
    parser = argparse.ArgumentParser(prog='wm bootstrap')
    parser.add_argument('--repo', type=Path)
    add_arguments(parser)
    return run(parser.parse_args(argv))
