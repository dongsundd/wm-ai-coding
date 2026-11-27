"""Dispatch the public CLI without intercepting tool arguments or streams."""
from __future__ import annotations
import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    prefix = argparse.ArgumentParser(add_help=False)
    prefix.add_argument('--repo')
    prefix.add_argument('command', nargs='?')
    command, _ = prefix.parse_known_args(argv)
    if command.command == 'bootstrap':
        from .commands.bootstrap import from_entry
        return from_entry(argv)
    from .commands import workflow
    args = workflow.parser(include_tools=True).parse_args(argv)
    handler = getattr(args, "handler", None)
    return handler(args) if handler else workflow.execute(args)
