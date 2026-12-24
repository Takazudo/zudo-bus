#!/usr/bin/env python3
"""Ensure compare-export.py rejects design changes in a regenerated package."""
import argparse
import io
import zipfile
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def shift_first_flash(data):
    # Move the first flashed pad 0.5 mm in X: a real copper change, not a header change.
    text = data.decode()
    match = re.search(r'^X(-?\d+)Y(-?\d+)D03\*$', text, re.M)
    moved = f'X{int(match.group(1)) + 500000}Y{match.group(2)}D03*'
    return (text[:match.start()] + moved + text[match.end():]).encode()


def stale_job(data):
    output = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(data)) as source, zipfile.ZipFile(output, 'w') as target:
        for name in source.namelist():
            target.writestr(name, source.read(name) + (b' ' if name.endswith('.gbrjob') else b''))
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('candidate', type=Path)
    args = parser.parse_args()
    cases = [
        ('cpl-row', 'pcb/cpl.csv', lambda d: d.replace(b',90\r\n', b',270\r\n', 1)),
        ('stale-zipped-job', 'pcb/zudo-bus-gerbers.zip', stale_job),
        ('moved-copper', 'pcb/gerbers/zudo-bus-F_Cu.gtl', shift_first_flash),
        ('missing-layer', 'pcb/gerbers/zudo-bus-B_Mask.gbs', lambda d: None),
        ('missing-document', 'source/doc/src/content/docs/overview/bench-acceptance.md', lambda d: None),
        ('changed-records', 'source/components/review-notes.json', lambda d: d + b' '),
        ('bom-line', 'pcb/bom.csv', lambda d: d + b'X,Y,Z,C1\r\n'),
    ]
    failed = 0
    for name, relative, mutate in cases:
        with tempfile.TemporaryDirectory(prefix='zudo-bus-compare-') as temporary:
            work = Path(temporary) / args.candidate.resolve().name
            shutil.copytree(args.candidate, work)
            target = work / relative
            changed = mutate(target.read_bytes())
            require_change = changed is None or changed != target.read_bytes()
            if changed is None:
                target.unlink()
            else:
                target.write_bytes(changed)
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/compare-export.py'), str(args.reference), str(work)],
                                    text=True, capture_output=True)
            ok = require_change and result.returncode != 0 and relative in result.stderr
            print(('PASS: rejected ' if ok else 'FAIL: ') + name, flush=True)
            failed += not ok
    if failed:
        sys.exit(f'{failed} comparison case(s) not rejected')


if __name__ == '__main__':
    main()
