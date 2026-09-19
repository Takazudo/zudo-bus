#!/usr/bin/env python3
"""Ensure the independent order verifier rejects common handoff corruption."""
import argparse
import csv
import io
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def csv_change(data, field, value, ref=None):
    rows = list(csv.DictReader(io.StringIO(data.decode())))
    row = next(r for r in rows if r['Designator'] == ref) if ref else rows[0]
    row[field] = value
    output = io.StringIO(newline='')
    writer = csv.DictWriter(output, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release', type=Path)
    args = parser.parse_args()
    cases = [
        ('wrong-part', 'pcb/bom.csv', lambda d: csv_change(d, 'JLCPCB Part #', 'C999999'), 'BOM purchasing IDs differ'),
        ('reflected-y', 'pcb/cpl.csv', lambda d: csv_change(d, 'Mid Y', '14.0000mm'), 'Wrong Y'),
        ('wrong-rotation', 'pcb/cpl.csv', lambda d: csv_change(d, 'Rotation', '37'), 'Wrong rotation'),
        ('u1-missing-or-double-correction', 'pcb/cpl.csv', lambda d: csv_change(d, 'Rotation', '270', 'U1'), 'Wrong rotation: U1'),
        ('missing-gerber', 'pcb/gerbers/zudo-bus-F_Cu.gtl', lambda d: None, 'Archive member mismatch'),
        ('changed-cover', 'jlc3dp/faston-cover-v2.stl', lambda d: d + b'corrupted', 'Cover hash differs'),
    ]
    with tempfile.TemporaryDirectory(prefix='zudo-bus-order-tests-') as temporary:
        copy = Path(temporary) / 'release'
        shutil.copytree(args.release, copy)
        for name, relative, mutate, expected in cases:
            target = copy / relative
            original = target.read_bytes()
            try:
                changed = mutate(original)
                if changed is None:
                    target.unlink()
                else:
                    target.write_bytes(changed)
                result = subprocess.run([sys.executable, str(ROOT / 'scripts/verify-jlcpcb.py'), str(copy)], text=True, capture_output=True)
                assert result.returncode != 0 and expected in result.stderr, (name, result.stdout, result.stderr)
                print('PASS: rejected', name, flush=True)
            finally:
                target.write_bytes(original)


if __name__ == '__main__':
    main()
