#!/usr/bin/env python3
"""Re-verify every archived order package from a copy and prove the archive is unchanged.

For each package in manufacturing/population.json 'archived':
1. the archived folder matches its SHA256SUMS and its handoff ZIP member-for-member;
2. verify-jlcpcb.py --archived --package succeeds on a temporary copy;
3. every regenerated file (README, renders, ZIP members) is byte-identical to the archive,
   except checks/independent-validation.json, whose parser warnings no longer embed the
   verifying machine's temporary path, and SHA256SUMS lines derived from that file.
"""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / 'manufacturing/jlcpcb'
VALIDATION = 'checks/independent-validation.json'


def require(ok, message):
    if not ok:
        raise SystemExit('FAIL: ' + message)


def neutral(data):
    value = json.loads(data)
    value['parser_warnings'] = [re.sub(r'^.*[/\\]', '', w.split(':', 1)[0]) + ':' + w.split(':', 1)[1]
                                for w in value['parser_warnings']]
    # The pre-correction 2026-09-20 verifier did not record an (empty) corrections field.
    if not value.get('user_confirmed_rotation_corrections'):
        value.pop('user_confirmed_rotation_corrections', None)
    return value


def tree(root):
    return {str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob('*')) if p.is_file()}


def main():
    names = json.loads((ROOT / 'manufacturing/population.json').read_text())['archived']
    for name, record in names.items():
        archived = ARCHIVE / name
        bundle = ARCHIVE / f'zudo-bus-order-{name}.zip'
        require(hashlib.sha256(bundle.read_bytes()).hexdigest() == record['handoff_sha256'], name + ': archived ZIP changed')
        files = tree(archived)
        sums = dict(reversed(line.split('  ', 1)) for line in files['SHA256SUMS'].decode().splitlines())
        require(set(sums) == set(files) - {'SHA256SUMS'}, name + ': SHA256SUMS does not list exactly the archived files')
        require(all(hashlib.sha256(files[n]).hexdigest() == s for n, s in sums.items()), name + ': archived checksum mismatch')
        with zipfile.ZipFile(bundle) as archive:
            require(len(archive.namelist()) == len(files) and {n: archive.read(n) for n in archive.namelist()} == files, name + ': handoff ZIP differs from folder')
        with tempfile.TemporaryDirectory(prefix='zudo-bus-archived-') as temporary:
            copy = Path(temporary) / name
            shutil.copytree(archived, copy)
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/verify-jlcpcb.py'), str(copy), '--archived', '--package'],
                                    text=True, capture_output=True)
            require(result.returncode == 0, name + ': verification failed\n' + result.stderr[-3000:])
            regenerated = tree(copy)
            require(set(regenerated) == set(files), name + ': regenerated file set differs')
            for relative, data in regenerated.items():
                if relative == VALIDATION:
                    require(neutral(data) == neutral(files[relative]), name + ': validation result differs')
                elif relative == 'SHA256SUMS':
                    left = [l for l in data.decode().splitlines() if not l.endswith('  ' + VALIDATION)]
                    right = [l for l in files[relative].decode().splitlines() if not l.endswith('  ' + VALIDATION)]
                    require(left == right, name + ': SHA256SUMS differs beyond the validation report')
                else:
                    require(data == files[relative], name + ': regenerated file differs: ' + relative)
            with zipfile.ZipFile(Path(temporary) / bundle.name) as archive:
                require(archive.testzip() is None and sorted(archive.namelist()) == sorted(regenerated), name + ': new ZIP members differ')
                require(all(archive.read(n) == regenerated[n] for n in regenerated), name + ': new ZIP content differs')
        require(tree(archived) == files, name + ': archived package was modified during the test')
        print(f'PASS: {name} archive intact; copy re-verified and repackaged identically', flush=True)


if __name__ == '__main__':
    main()
