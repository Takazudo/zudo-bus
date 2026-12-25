#!/usr/bin/env python3
"""Ensure the independent order verifier rejects common handoff corruption.

Every case runs on a temporary copy. With --archived, content cases also rewrite
SHA256SUMS so the deeper checks are exercised, not only the checksum gate.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VERIFY = ROOT / 'scripts/verify-jlcpcb.py'


def csv_change(data, field, value, ref=None):
    rows = list(csv.DictReader(io.StringIO(data.decode())))
    row = next(r for r in rows if r['Designator'] == ref) if ref else rows[0]
    row[field] = value
    output = io.StringIO(newline='')
    writer = csv.DictWriter(output, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode()


def rewrite_sums(release):
    sums = release / 'SHA256SUMS'
    if not sums.exists():
        return
    names = [line.split('  ', 1)[1] for line in sums.read_text().splitlines()]
    # A forger would also list any file they added, so the content check itself must catch it.
    names += sorted(p.relative_to(release).as_posix() for p in release.rglob('*')
                    if p.is_file() and p != sums and p.relative_to(release).as_posix() not in names)
    sums.write_text(''.join(hashlib.sha256((release / n).read_bytes()).hexdigest() + '  ' + n + '\n'
                            for n in names if (release / n).exists()))


def population_change(key, value):
    def build(config_path, release_name):
        config = json.loads((ROOT / 'manufacturing/population.json').read_text())
        target = config['archived'].get(release_name, config['current'])
        target[key] = value(target[key])
        config_path.write_text(json.dumps(config))
    return build


def corrupt_job(release, change, zip_only=False):
    path = release / 'pcb/gerbers/zudo-bus-job.gbrjob'
    job = json.loads(path.read_bytes())
    copper = [item for item in job['MaterialStackup'] if item['Type'] == 'Copper']
    if change == 'missing':
        del copper[0]['Thickness']
    elif change == 'asymmetric':
        copper[1]['Thickness'] = .035
    else:
        for item in copper:
            item['Thickness'] = .035
    data = json.dumps(job).encode()
    if not zip_only:
        path.write_bytes(data)
    with zipfile.ZipFile(release / 'pcb/zudo-bus-gerbers.zip', 'w') as archive:
        for member in path.parent.iterdir():
            archive.writestr(member.name, data if member == path else member.read_bytes())


def corrupt_pcb(release):
    pcb = release / 'source/zudo-bus.kicad_pcb'
    pcb.write_text(pcb.read_text().replace('(thickness 0.07)', '(thickness 0.035)', 1))
    manifest = release / 'manifest.json'
    data = json.loads(manifest.read_bytes())
    data['export_board_sha256'] = hashlib.sha256(pcb.read_bytes()).hexdigest()
    manifest.write_text(json.dumps(data))


def run_verify(release, archived, config=None):
    command = [sys.executable, str(VERIFY), str(release)]
    if archived:
        command.append('--archived')
    if config:
        command += ['--population', str(config)]
    return subprocess.run(command, text=True, capture_output=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('release', type=Path)
    parser.add_argument('--archived', action='store_true', help='pass --archived to the verifier')
    args = parser.parse_args()
    content_cases = [
        ('wrong-part', 'pcb/bom.csv', lambda d: csv_change(d, 'JLCPCB Part #', 'C999999'), 'BOM purchasing IDs differ'),
        ('reflected-y', 'pcb/cpl.csv', lambda d: csv_change(d, 'Mid Y', '14.0000mm'), 'Wrong Y'),
        ('wrong-rotation', 'pcb/cpl.csv', lambda d: csv_change(d, 'Rotation', '37'), 'Wrong rotation'),
        ('missing-gerber', 'pcb/gerbers/zudo-bus-F_Cu.gtl', lambda d: None, 'Archive member mismatch'),
        ('extra-exclusion', 'pcb/excluded.csv', lambda d: d + b'U1,Fabricated PCB feature\r\n', 'Exclusion list differs'),
    ]
    config = json.loads((ROOT / 'manufacturing/population.json').read_text())
    population = config['archived'].get(args.release.name, config['current'])
    if population['slotted_edge_and_cover']:
        content_cases.append(('changed-cover', 'jlc3dp/faston-cover-v2.stl', lambda d: d + b'corrupted', 'Cover hash differs'))
    else:
        content_cases.append(('unexpected-cover', 'jlc3dp/faston-cover-v2.stl', lambda d: b'x', 'Unexpected cover files'))
    # Each recorded vendor rotation correction must be rejected when its CPL row reverts to the native angle.
    manifest = json.loads((args.release / 'manifest.json').read_text())
    for ref, c in sorted(manifest.get('rotation_corrections', {}).items()):
        native = f"{c['expected_native_degrees']:g}"
        content_cases.append((ref.lower() + '-missing-or-double-correction', 'pcb/cpl.csv',
                              lambda d, ref=ref, native=native: csv_change(d, 'Rotation', native, ref), 'Wrong rotation: ' + ref))
    if population.get('cpl_rotations'):
        content_cases.append(('dropped-correction-record', 'source/manufacturing/jlcpcb-rotation-corrections.json',
                              lambda d: b'{}\n', 'Source snapshot changed'))
    legacy = not population['handoff_checks']
    if not legacy:
        content_cases += [
            ('order-copper', 'ORDER-NOTES.md', lambda d: d.replace(b'2 oz', b'1 oz'), 'Missing or inconsistent copper order'),
            ('order-path', 'ORDER-NOTES.md', lambda d: d + b'\n[missing](missing.md)', 'Broken bundle reference'),
            ('missing-budget', 'source/doc/src/content/docs/overview/power-budget.md', lambda d: None, 'Missing handoff document'),
            ('missing-bench', 'source/doc/src/content/docs/overview/bench-acceptance.md', lambda d: None, 'Missing handoff document'),
            ('manifest-copper', 'manifest.json', lambda d: d.replace(b'finished_copper_mm', b'missing'), 'Missing or inconsistent manifest copper'),
            ('tht-identity', 'pcb/through-hole-review.csv', lambda d: csv_change(d, 'LCSC Part', 'C99999'), 'Through-hole review differs'),
        ]
    checksum_cases = [
        ('unlisted-edit', 'ORDER-NOTES.md', lambda d: d + b'\nedited', 'Archived package checksum mismatch'),
        ('extra-file', 'pcb/extra.csv', lambda d: b'x', 'Archived package files differ from SHA256SUMS'),
    ]
    config_cases = [
        ('population-count', population_change('fitted_parts', lambda v: v - 1), 'Population differs from manufacturing/population.json'),
        ('population-exclusions', population_change('excluded_pcb_features', lambda v: v[:-1]),
         'Exclusions differ from manufacturing/population.json'),
        ('population-outline', population_change('outline_mm', lambda v: [v[0] - 1, v[1]]), 'Wrong outline size'),
    ]
    if population.get('cpl_rotations'):
        config_cases.append(('population-rotation', population_change('cpl_rotations', lambda v: {**v, 'Q1': 270}), 'Wrong rotation: Q1'))
    failures = []

    def expect(name, result, expected):
        ok = result.returncode != 0 and expected in result.stderr
        print(('PASS: rejected ' if ok else 'FAIL: accepted or wrong reason ') + name, flush=True)
        if not ok:
            failures.append((name, result.stderr[-2000:]))

    with tempfile.TemporaryDirectory(prefix='zudo-bus-order-tests-') as temporary:
        # Verification rewrites its own reports, so every run starts from a pristine copy.
        copy = Path(temporary) / 'pristine' / args.release.resolve().name
        shutil.copytree(args.release, copy)

        def fresh(name):
            work = Path(temporary) / ('case-' + name) / copy.name
            shutil.copytree(copy, work)
            return work

        baseline = run_verify(fresh('baseline'), args.archived)
        if baseline.returncode != 0:
            sys.exit('Unmodified copy does not verify:\n' + baseline.stderr[-2000:])
        print('PASS: unmodified copy verifies', flush=True)
        cases = content_cases + (checksum_cases if args.archived else [])
        for name, relative, mutate, expected in cases:
            work = fresh(name)
            target = work / relative
            target.parent.mkdir(exist_ok=True)
            changed = mutate(target.read_bytes() if target.exists() else b'')
            if changed is None:
                target.unlink()
            else:
                target.write_bytes(changed)
            if args.archived and (name, relative, mutate, expected) in content_cases:
                rewrite_sums(work)
            expect(name, run_verify(work, args.archived), expected)
            shutil.rmtree(work.parent)
        if not legacy:
            for name in ('35um', 'asymmetric', 'missing', 'zip-only', 'pcb'):
                work = fresh(name)
                if name == 'pcb':
                    corrupt_pcb(work)
                    expected = 'Missing or inconsistent PCB copper'
                else:
                    corrupt_job(work, name, zip_only=name == 'zip-only')
                    expected = 'Stale archived layer' if name == 'zip-only' else 'Missing or inconsistent Gerber job copper'
                if args.archived:
                    rewrite_sums(work)
                expect(name, run_verify(work, args.archived), expected)
                shutil.rmtree(work.parent)
        for name, build, expected in config_cases:
            config = Path(temporary) / (name + '.json')
            build(config, copy.name)
            work = fresh(name)
            expect(name, run_verify(work, args.archived, config), expected)
            shutil.rmtree(work.parent)
        guarded = subprocess.run([sys.executable, str(VERIFY), str(ROOT / 'manufacturing/jlcpcb/2026-09-20-r2'), '--archived'],
                                 text=True, capture_output=True)
        expect('in-place-archive-rewrite', guarded, 'Refusing to rewrite archived package')
    if failures:
        for name, stderr in failures:
            print('---', name, '\n' + stderr, file=sys.stderr)
        sys.exit(f'{len(failures)} negative case(s) not rejected as expected')


if __name__ == '__main__':
    main()
