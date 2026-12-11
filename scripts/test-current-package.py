#!/usr/bin/env python3
"""Exercise release checks without editing the captured r4 package."""
import csv
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

spec = importlib.util.spec_from_file_location('current', Path(__file__).with_name('check-current-package.py'))
current = importlib.util.module_from_spec(spec)
spec.loader.exec_module(current)


class CurrentPackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        mfg = current.ROOT / 'manufacturing'
        name = json.loads((mfg / 'population.json').read_text())['current']['reference_package']
        cls.release = mfg / 'jlcpcb' / name
        cls.geometry = current.board_vias(cls.release / 'raw/zudo-bus-before-refill.kicad_pcb')
        cls.budget = (cls.release / 'checks/power-budget.json').read_text()

    def test_valid_reference(self):
        current.main()

    def test_bad_checksum_or_stale_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            release = Path(tmp) / 'example'
            release.mkdir()
            bundle = Path(tmp) / 'test.zip'
            member = release / 'data'
            member.write_bytes(b'original')
            sums = release / 'SHA256SUMS'
            sums.write_text(f'{current.digest(member)}  data\n')
            with zipfile.ZipFile(bundle, 'w') as archive:
                archive.write(sums, sums.name)
                archive.writestr(member.name, b'stale')
            with self.assertRaisesRegex(ValueError, 'Stale handoff member'):
                current.check_bundle(release, bundle)
            member.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'Checksum mismatch'):
                current.check_bundle(release, bundle)

    def test_stale_public_download(self):
        handoff = self.release.parent / f'zudo-bus-order-{self.release.name}.zip'
        public = current.ROOT / 'doc/public'
        read = Path.read_bytes
        target = public / 'orders' / self.release.name / 'cpl.csv'
        with patch.object(Path, 'read_bytes', lambda path: b'changed' if path == target else read(path)):
            with self.assertRaisesRegex(ValueError, 'Stale public download'):
                current.check_downloads(self.release, handoff, public)

    def test_missing_intermediate_screen(self):
        data = json.loads(self.budget)
        del data['copper']['2oz']['screens'][current.TRIP]['faston']['J103']
        with self.assertRaisesRegex(ValueError, 'Incomplete'):
            current.check_budget(data, self.geometry)

    def test_foreign_geometry(self):
        data = json.loads(self.budget)
        elements = data['copper']['2oz']['screens']['M1']['screw']['J101']['elements']
        next(r for r in elements if r['kind'] == 'via')['branches'][0]['at'] = [0, 0]
        with self.assertRaisesRegex(ValueError, 'Via coordinates differ'):
            current.check_budget(data, self.geometry)

    def test_incorrect_pair_current(self):
        with (self.release / 'source/manufacturing/r4-via-sharing.tsv').open(newline='') as f:
            pairs = list(csv.DictReader(f, delimiter='\t'))
        pairs[0]['via_1_A'] = '1.5'
        with self.assertRaisesRegex(ValueError, 'Via sharing mismatch'):
            current.check_sharing(json.loads(self.budget), pairs)


if __name__ == '__main__':
    unittest.main()
