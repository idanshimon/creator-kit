"""Create/check an agent's per-component upgrade ledger. No network or installs."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def component(path):
    p = path.split("/")
    if p[0] == 'templates' and len(p) > 2:
        return '/'.join(p[:-1]) if p[1] in ('blog', 'overlays') else '/'.join(p[:2])
    if p[0] in ('skills', 'examples', 'integrations', 'creator_tools', 'scripts', 'openspec') and len(p) > 1:
        return '/'.join(p[:2])
    if p[0] == 'studio-ui' and len(p) >= 3 and p[1] == 'src':
        return '/'.join(p[:3])
    if p[0] in ('creator.py', 'upstream-lock.json', 'studio-ui', 'docs', 'tests'):
        return p[0]
    return 'repository' if len(p) == 1 else p[0]


def inventory():
    paths = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
    rows = {}
    for p in filter(None, paths):
        rows.setdefault(component(p), []).append(p)
    return rows


def new_plan(groups):
    return {'date': datetime.now(timezone.utc).isoformat(), 'model_selection': '', 'components': {
        k: {'files': v, 'status': 'pending', 'freshness': '', 'opportunity': '', 'decision': '', 'evidence': ''}
        for k, v in sorted(groups.items())}}


def check(plan, groups):
    errors = []
    if not isinstance(plan, dict) or not isinstance(plan.get('components'), dict):
        return ['missing components mapping']
    if not str(plan.get('model_selection') or '').strip():
        errors.append('missing model selection / availability evidence')
    rows = plan['components']
    for key in sorted(set(groups) | set(rows)):
        row = rows.get(key)
        if key not in groups or not isinstance(row, dict) or row.get('files') != groups[key]:
            errors.append(f'{key}: coverage drift; reconcile against a fresh plan')
            continue
        for field in ('freshness', 'opportunity', 'decision', 'evidence'):
            if not isinstance(row.get(field), str) or not row[field].strip():
                errors.append(f'{key}: missing {field}')
        if row.get('status') not in ('upgraded', 'retained', 'deferred', 'blocked'):
            errors.append(f'{key}: pending or invalid status')
    return errors


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--plan', type=Path, help='Create new JSON ledger; refuses overwrite')
    mode.add_argument('--check', type=Path, help='Check coverage and completion, not truth of evidence')
    args = p.parse_args(); groups = inventory()
    if args.plan:
        args.plan.parent.mkdir(parents=True, exist_ok=True)
        with args.plan.open('x', encoding='utf8') as f:
            json.dump(new_plan(groups), f, indent=2); f.write('\n')
        print(f'{len(groups)} review units; {sum(map(len, groups.values()))} tracked files')
        return 0
    data = json.loads(args.check.read_text(encoding='utf8')); errors = check(data, groups)
    if errors:
        print('\n'.join(errors), file=sys.stderr); return 1
    from collections import Counter
    counts = Counter(r['status'] for r in data['components'].values())
    print('Coverage complete (not a release approval):', dict(counts)); return 0


if __name__ == '__main__':
    sys.exit(main())
