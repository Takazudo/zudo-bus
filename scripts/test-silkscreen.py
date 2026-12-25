#!/usr/bin/env python3
"""Prove that check-silkscreen.py rejects misleading labels. Run with KiCad's Python."""
import importlib.util
from pathlib import Path
import unittest

import pcbnew as pcb

spec = importlib.util.spec_from_file_location('silk', Path(__file__).with_name('check-silkscreen.py'))
silk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(silk)


def at(x, y):
    return pcb.VECTOR2I_MM(x, y)


class SilkscreenTests(unittest.TestCase):
    def setUp(self):
        self.board = pcb.LoadBoard(str(silk.ROOT / 'zudo-bus.kicad_pcb'))

    def label(self, ref):
        return self.board.FindFootprintByReference(ref).Reference()

    def rail(self, name, x, y, layer=pcb.F_SilkS):
        return min((d for d in self.board.GetDrawings()
                    if d.GetClass() == 'PCB_TEXT' and d.GetLayer() == layer and d.GetText() == name),
                   key=lambda d: (d.GetPosition() - at(x, y)).EuclideanNorm())

    def assertRejected(self, expected):
        problems = silk.check(self.board)
        self.assertTrue(any(expected in p for p in problems), (expected, problems))

    def test_current_board_passes(self):
        self.assertEqual(silk.check(self.board), [])

    def test_hidden_designator(self):
        self.label('Q1').SetVisible(False)
        self.assertRejected('Q1: designator is not on the silkscreen')

    def test_label_on_another_part(self):
        self.label('D5').SetPosition(self.board.FindFootprintByReference('Q3').GetPosition())
        self.assertRejected('D5: text lies on Q3')

    def test_label_between_two_parts_of_one_type(self):
        # Its position before the review: as near to D3 as to D9.
        self.label('D9').SetPosition(at(25.38, 12.62))
        self.assertRejected('D9: designator is')

    def test_wrong_rail_at_a_terminal(self):
        for layer in silk.SILK:
            with self.subTest(self.board.GetLayerName(layer)):
                text = self.rail('+12V', 3.66, 32, layer)
                text.SetText('+5V')
                self.assertRejected('P2 pin 2: nearest rail name is +5V, but the pad is +12V')
                text.SetText('+12V')

    def test_swapped_terminal_names(self):
        first, second = self.rail('+12V', 3.4, 30.4), self.rail('+5V', 8.1, 30.4)
        here, there = first.GetPosition(), second.GetPosition()
        first.SetPosition(there)
        second.SetPosition(here)
        self.assertRejected('P2 pin 1: nearest rail name is +12V, but the pad is +5V')

    def test_wrong_rail_at_led_and_test_point(self):
        self.rail('-12V', 23.4, 16.15).SetText('+12V')
        self.assertRejected('LED1: nearest rail name is +12V, but the pad is -12V')
        self.rail('GND', 14.5, 8.9).SetText('-12V')
        self.assertRejected('TP6: nearest rail name is -12V, but the pad is GND')

    def test_label_under_a_screw(self):
        self.rail('-12V', 34.45, 16.8).SetPosition(self.board.FindFootprintByReference('H2').GetPosition())
        self.assertRejected('mm of the centre of H2')


if __name__ == '__main__':
    unittest.main()
