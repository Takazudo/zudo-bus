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
        cls.leg = json.loads((fit.ROOT / 'mechanical/adhesive-leg/spec.json').read_text())
        with (fit.ROOT / 'components/bom.csv').open(newline='') as stream:
            cls.codes = {r.strip(): row['LCSC Part'] for row in csv.DictReader(stream) for r in row['Designators'].split(',')}
        cls.board = pcb.LoadBoard(str(fit.ROOT / 'zudo-bus.kicad_pcb'))

    def closest(self, case, screen, change=lambda spec: None, change_leg=lambda leg: None):
        data, leg = copy.deepcopy(self.spec), copy.deepcopy(self.leg)
        change(data)
        change_leg(leg)
        rows = fit.check(self.board, self.codes, data, leg)['cases'][case]
        return min(row[screen] for row in rows.values() if screen in row)

    def test_every_connector_has_plug_or_wire_volume(self):
        _, volumes = fit.board_volumes(self.board, self.codes, self.spec, self.leg)
        self.assertEqual(sum(n.endswith(' plug') for n in volumes), 12)
        self.assertEqual(sum(n.endswith(' wires') for n in volumes), 4)
        self.assertEqual(sum(n.endswith(' leg pole') for n in volumes), 12)

    def test_bodies_match_the_drawings(self):
        # C8465: 2 x 5.08 mm wide plus 0.6 mm dovetail, 10 mm deep. C4749189: 27.94 mm wide.
        _, volumes = fit.board_volumes(self.board, self.codes, self.spec, self.leg)
        for ref in ('P1', 'P2', 'P7', 'P8'):
            x0, x1, y0, y1 = volumes[ref][:4]
            self.assertTrue(10.1 <= x1 - x0 <= 11.2, x1 - x0)
            self.assertTrue(10 <= y1 - y0 <= 10.5, y1 - y0)
            self.assertAlmostEqual(max(abs(y0), abs(y1)), 21, delta=.2)
        for number in range(101, 113):
            x0, x1 = volumes[f'J{number}'][:2]
            self.assertTrue(27.9 <= x1 - x0 <= 28.5, x1 - x0)

    def test_wall_clearance_follows_the_outline(self):
        # The bases of the end legs stand 1.5 mm out of the 212 mm board.
        self.assertAlmostEqual(self.closest('printed-5mm', 'side_parts')[0], 5.7, places=3)
        self.assertEqual(self.closest('printed-5mm', 'side_parts',
                                      lambda s: s['cases']['printed-5mm'].update(inner_width=215))[0], 0)

    def test_components_hang_below_the_board(self):
        _, volumes = fit.board_volumes(self.board, self.codes, self.spec, self.leg)
        for name, box in volumes.items():
            above = name == 'PCB' or name.endswith(('leads', 'screw head'))
            self.assertTrue(box[4] >= 0 if above else box[5] <= 0, name)

    def test_layout_is_seen_from_the_back(self):
        # KiCad shows P1 upper left from the component side. From the back it is upper right.
        _, volumes = fit.board_volumes(self.board, self.codes, self.spec, self.leg)
        self.assertGreater(volumes['P1'][0], 0)
        self.assertGreater(volumes['P1'][2], 0)

    def test_terminal_clears_the_floor_only_on_the_tall_leg(self):
        distance, item, _ = self.closest('metal-r15', 'floor')
        self.assertAlmostEqual(distance, 3.8, places=3)
        self.assertRegex(item, r'^P\d')
        # The tallest bought adhesive leg found is 11 mm.
        self.assertEqual(self.closest('metal-r15', 'floor', change_leg=lambda g: g.update(seat_height_mm=11))[0], 0)

    def test_wide_pole_hits_a_header(self):
        self.assertGreater(self.closest('board alone', 'parts')[0], 0.3)
        distance, item, other = self.closest('board alone', 'parts', change_leg=lambda g: g['pole'].update(diameter_mm=8.2))
        self.assertEqual(distance, 0)
        self.assertRegex(item, 'leg pole')
        self.assertRegex(other, r'^J\d')

    def test_thick_tape_hits_the_side_frame(self):
        self.assertEqual(self.closest('metal-r15', 'side_frame', lambda s: s.update(tape_max_mm=6))[0], 0)

    def test_long_plug_hits_the_metal_bracket(self):
        distance, item, other = self.closest('metal-r15', 'side_parts', lambda s: s['plug_mm'].update(reach=18))
        self.assertEqual(distance, 0)
        self.assertIn('plug', item)
        self.assertIn('floor bracket', other)

    def test_long_lead_hits_the_side_frame(self):
        self.assertEqual(self.closest('metal-r15', 'side_frame', lambda s: s.update(lead_above_mm=8))[0], 0)


if __name__ == '__main__':
    unittest.main()
