"""Bounded read-only environment checks; never shell execution or installation."""
import os
import ipaddress
from pathlib import Path
import shutil
import socket


def validate_preconditions(checks):
    if not isinstance(checks, list) or len(checks) > 32:
        raise ValueError('preflight must be a list of at most 32 typed conditions')
    for check in checks:
        if not isinstance(check, dict) or check.get('kind') not in {'env', 'file', 'executable', 'tcp'}:
            raise ValueError('unsupported preflight condition')
        kind = check['kind']
        fields = {'env': {'kind', 'name'}, 'file': {'kind', 'path'},
                  'executable': {'kind', 'name'}, 'tcp': {'kind', 'host', 'port'}}[kind]
        if set(check) != fields:
            raise ValueError('preflight condition has missing or unknown fields')
        if kind == 'tcp':
            if type(check['port']) is not int or not 1 <= check['port'] <= 65535 or not isinstance(check['host'], str) or not check['host'].strip():
                raise ValueError('preflight tcp needs a host and valid port')
            if check['host'] != 'localhost':
                try:
                    ipaddress.ip_address(check['host'])
                except ValueError as exc:
                    raise ValueError('bounded tcp preflight needs an IP address or localhost') from exc
        elif not isinstance(check.get('path' if kind == 'file' else 'name'), str) or not check.get('path' if kind == 'file' else 'name').strip():
            raise ValueError('preflight needs an explicit nonempty name/path')


def inspect_preconditions(repo: Path, checks: list[dict]) -> dict:
    validate_preconditions(checks)
    results = []
    for check in checks:
        kind = check['kind']
        if kind == 'env':
            available = bool(os.environ.get(check['name']))
        elif kind == 'executable':
            available = shutil.which(check['name']) is not None
        elif kind == 'file':
            path = (repo / check['path']).resolve()
            if not path.is_relative_to(repo.resolve()):
                raise ValueError('preflight file escapes repository')
            available = path.is_file()
        else:
            try:
                host = '127.0.0.1' if check['host'] == 'localhost' else check['host']
                with socket.create_connection((host, check['port']), timeout=1):
                    available = True
            except OSError:
                available = False
        # Report field names/explicit endpoints, never resolved environment values.
        results.append({**check, 'available': available})
    return {'ready': all(check['available'] for check in results), 'checks': results,
            'limits': ['TCP reachability does not validate credentials or database isolation']}
