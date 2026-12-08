"""Validate a Claude Code managed-settings file against the shapes frozen in key-shapes.md.

Plan harness-native-standards, Phase 3, task t-1-2-2. Stdlib only, offline, ASCII output.
Exit codes: 0 valid, 1 invalid, 2 usage error.
"""
import argparse
import json
import re
import sys

BOOL_KEYS = ('allowManagedHooksOnly', 'disableSideloadFlags', 'allowManagedModsOnly')
VERSION = re.compile('^[0-9]+[.][0-9]+[.][0-9]+$')


def ascii_text(value):
    return str(value).encode('ascii', 'backslashreplace').decode('ascii')


def check(data):
    """Return the list of shape errors; an empty list means valid."""
    if not isinstance(data, dict):
        return ['the root is not a JSON object']
    errors = []
    for key in BOOL_KEYS:
        if key in data and not isinstance(data[key], bool):
            errors.append('%s must be a boolean' % key)
    if data.get('allowManagedPermissionRulesOnly') is True:
        errors.append('allowManagedPermissionRulesOnly must not be set (D-22)')
    perms = data.get('permissions', {})
    if not isinstance(perms, dict):
        errors.append('permissions must be an object')
        perms = {}
    if 'disableBypassPermissionsMode' in perms and perms['disableBypassPermissionsMode'] != 'disable':
        errors.append('permissions.disableBypassPermissionsMode must be "disable"')
    for key in ('allow', 'deny', 'ask'):
        rules = perms.get(key, [])
        if not isinstance(rules, list) or not all(isinstance(r, str) and r for r in rules):
            errors.append('permissions.%s must be a list of non-empty strings' % key)
    if 'requiredMinimumVersion' in data:
        value = data['requiredMinimumVersion']
        if not (isinstance(value, str) and VERSION.match(value)):
            errors.append('requiredMinimumVersion must be a version string such as 2.1.292')
    return errors


def main():
    parser = argparse.ArgumentParser(description='Validate a managed-settings file against the frozen key shapes.')
    parser.add_argument('file', help='path of the managed-settings JSON file')
    parser.add_argument('--json', action='store_true', help='print a JSON report')
    args = parser.parse_args()
    try:
        with open(args.file, encoding='utf-8') as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        errors = ['cannot read or parse the file: %s' % ascii_text(exc)]
    else:
        errors = check(data)
    if args.json:
        print(json.dumps({'file': ascii_text(args.file), 'valid': not errors, 'errors': errors}, ensure_ascii=True))
    else:
        print('VALID' if not errors else 'INVALID')
        for error in errors:
            print('  - ' + error)
    return 0 if not errors else 1


if __name__ == '__main__':
    sys.exit(main())
