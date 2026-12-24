#!/usr/bin/env python3
"""Check that the case-fit screen rejects boards, parts and plugs that do not fit."""
import copy
import csv
import importlib.util
import json
from pathlib import Path
import unittest

import pcbnew as pcb

spec = importlib.util.spec_from_file_location('case_fit', Path(__file__).with_name('check-case-fit.py'))
fit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fit)


class CaseFitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = json.loads((fit.ROOT / 'mechanical/case-fit.json').read_text())
        with (fit.ROOT / 'components/bom.csv').open(newline='') as stream:
            cls.codes = {r.strip(): row['LCSC Part'] for row in csv.DictReader(stream) for r in row['Designators'].split(',')}
        cls.board = pcb.LoadBoard(str(fit.ROOT / 'zudo-bus.kicad_pcb'))

    def closest(self, case, screen, change=lambda spec: None):
        data = copy.deepcopy(self.spec)
        change(data)
        rows = fit.check(self.board, self.codes, data)['cases'][case]
        return min(row[screen] for row in rows.values() if screen in row)

    def test_every_connector_has_plug_or_wire_volume(self):
        _, volumes = fit.board_volumes(self.board, self.codes, self.spec)
        self.assertEqual(sum(n.endswith(' plug') for n in volumes), 12)
        self.assertEqual(sum(n.endswith(' wires') for n in volumes), 4)

    def test_bodies_match_the_drawings(self):
        # C8465: 2 x 5.08 mm wide plus 0.6 mm dovetail, 10 mm deep. C4749189: 27.94 mm wide.
        _, volumes = fit.board_volumes(self.board, self.codes, self.spec)
        for ref in ('P1', 'P2', 'P7', 'P8'):
            x0, x1, y0, y1 = volumes[ref][:4]
            self.assertTrue(10.1 <= x1 - x0 <= 11.2, x1 - x0)
            self.assertTrue(10 <= y1 - y0 <= 10.5, y1 - y0)
            self.assertAlmostEqual(max(abs(y0), abs(y1)), 21, delta=.2)
        for number in range(101, 113):
            x0, x1 = volumes[f'J{number}'][:2]
            self.assertTrue(27.9 <= x1 - x0 <= 28.5, x1 - x0)

    def test_wall_clearance_follows_the_outline(self):
        self.assertAlmostEqual(self.closest('printed-5mm', 'side_parts')[0], 3.2, places=3)
        self.assertEqual(self.closest('printed-5mm', 'side_parts',
                                      lambda s: s['cases']['printed-5mm'].update(inner_width=219))[0], 0)

    def test_tall_terminal_hits_the_side_frame(self):
        self.assertEqual(self.closest('metal-r15', 'side_frame', lambda s: s['part_height_mm'].update(C8465=21))[0], 0)

    def test_long_plug_hits_the_metal_bracket(self):
        distance, item, other = self.closest('metal-r15', 'side_parts', lambda s: s['plug_mm'].update(reach=18))
        self.assertEqual(distance, 0)
        self.assertIn('plug', item)
        self.assertIn('floor bracket', other)

    def test_long_lead_hits_the_floor(self):
        self.assertEqual(self.closest('metal-r15', 'floor', lambda s: s.update(lead_below_mm=6))[0], 0)


if __name__ == '__main__':
    unittest.main()
