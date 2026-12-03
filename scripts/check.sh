#!/usr/bin/env bash
# Local, offline checks for the organizing repository.
set -euo pipefail
workspace_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$workspace_root"

for script in scripts/*.sh; do
  bash -n "$script"
done

python3 -B - <<'PY'
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, 'scripts')
from repos import load_manifest

root = Path.cwd()
ignored = (root / '.gitignore').read_text().splitlines()
for entry in load_manifest(root / 'repos.json'):
    if f"/{entry['path']}/" not in ignored:
        raise SystemExit(f"Checkout must be ignored: {entry['path']}")

for required in ['AGENTS.md', '.agents/skills/inventory-infrastructure/SKILL.md']:
    if not (root / required).is_file():
        raise SystemExit(f'Missing agent context: {required}')

for path in [root / 'README.md', root / 'AGENTS.md', *sorted((root / 'docs').rglob('*.md'))]:
    for target in re.findall(r'\]\(([^)]+)\)', path.read_text()):
        if '://' in target or target.startswith('#'):
            continue
        if not (path.parent / target.split('#')[0]).exists():
            raise SystemExit(f'Broken link in {path.relative_to(root)}: {target}')

for path in sorted((root / 'docs/diagrams').glob('*.drawio')):
    if ET.parse(path).getroot().tag != 'mxfile':
        raise SystemExit(f'Unexpected diagram format: {path.relative_to(root)}')
PY

printf '%s\n' 'Workspace checks passed (shell syntax, manifest, ignore rules, context, links and diagram XML).'
