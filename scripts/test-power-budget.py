#!/usr/bin/env python3
"""Check the power-budget copper extraction against synthetic geometry with known resistance."""
import importlib.util
import math
from pathlib import Path
import unittest

import numpy as np
import pcbnew as pcb

MODULE_PATH = Path(__file__).with_name('power-budget.py')
spec = importlib.util.spec_from_file_location('power_budget', MODULE_PATH)
pb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pb)

T = 63e-6
RHO = pb.copper_rho()


def mm(v):
    return pcb.FromMM(v)


class Synthetic:
    def __init__(self):
        self.board = pcb.BOARD()
        self.net = pcb.NETINFO_ITEM(self.board, 'N')
        self.board.Add(self.net)

    def pad(self, ref, xy, size=1.0, tht=False):
        fp = pcb.FOOTPRINT(self.board)
        fp.SetReference(ref)
        self.board.Add(fp)
        pad = pcb.PAD(fp)
        pad.SetNumber('1')
        if tht:
            pad.SetAttribute(pcb.PAD_ATTRIB_PTH)
            pad.SetDrillSize(pcb.VECTOR2I(mm(size / 2), mm(size / 2)))
            pad.SetLayerSet(pad.PTHMask())
        else:
            pad.SetAttribute(pcb.PAD_ATTRIB_SMD)
            pad.SetLayerSet(pad.SMDMask())
        pad.SetShape(pcb.F_Cu, pcb.PAD_SHAPE_RECTANGLE)
        pad.SetSize(pcb.F_Cu, pcb.VECTOR2I(mm(size), mm(size)))
        pad.SetPosition(pcb.VECTOR2I(mm(xy[0]), mm(xy[1])))
        pad.SetNet(self.net)
        fp.Add(pad)

    def track(self, a, b, width, layer=pcb.F_Cu):
        t = pcb.PCB_TRACK(self.board)
        t.SetStart(pcb.VECTOR2I(mm(a[0]), mm(a[1])))
        t.SetEnd(pcb.VECTOR2I(mm(b[0]), mm(b[1])))
        t.SetWidth(mm(width))
        t.SetLayer(layer)
        t.SetNet(self.net)
        self.board.Add(t)

    def via(self, xy, drill=0.3, dia=0.6):
        v = pcb.PCB_VIA(self.board)
        v.SetPosition(pcb.VECTOR2I(mm(xy[0]), mm(xy[1])))
        v.SetDrill(mm(drill))
        v.SetWidth(mm(dia))
        v.SetNet(self.net)
        self.board.Add(v)

    def resistance(self, a='A', b='B'):
        nw = pb.build_network(self.board, 'N', T)
        pb.define_port(nw, a, [a + '.1'])
        pb.define_port(nw, b, [b + '.1'])
        nw.finalize()
        v = nw.solve_ports(a, [b])[b]
        return -v[nw.port_index(b)]


def track_r(length_mm, width_mm):
    return RHO * length_mm * 1e-3 / (width_mm * 1e-3 * T)


class CopperExtractionTests(unittest.TestCase):
    def test_straight_track(self):
        s = Synthetic()
        s.pad('A', (0, 0))
        s.pad('B', (10, 0))
        s.track((0, 0), (10, 0), 0.7)
        self.assertAlmostEqual(s.resistance(), track_r(10, 0.7), delta=1e-9)

    def test_t_junction_splits_the_through_track(self):
        s = Synthetic()
        s.pad('A', (0, 0))
        s.pad('B', (10, 10))
        s.pad('C', (20, 0))
        s.track((0, 0), (20, 0), 1.0)
        s.track((10, 0), (10, 10), 0.5)
        expected = track_r(10, 1.0) + track_r(10, 0.5)
        self.assertAlmostEqual(s.resistance(), expected, delta=1e-9)

    def test_unjoined_track_is_reported(self):
        s = Synthetic()
        s.pad('A', (0, 0))
        s.pad('B', (10, 10))
        s.track((0, 0), (20, 0), 1.0)
        s.track((10, 2), (10, 10), 0.5)
        with self.assertRaisesRegex(ValueError, 'not connected'):
            s.resistance()

    def test_via_joins_layers_through_barrel(self):
        s = Synthetic()
        s.pad('A', (0, 0))
        s.pad('B', (10, 5), size=2.0, tht=True)
        s.track((0, 0), (10, 0), 1.0, pcb.F_Cu)
        s.via((10, 0))
        s.track((10, 0), (10, 5), 1.0, pcb.B_Cu)
        barrel = RHO * 1.6e-3 / (math.pi * 0.3e-3 * pb.VIA_PLATING_UM * 1e-6)
        expected = track_r(10, 1.0) + barrel + track_r(5, 1.0)
        self.assertAlmostEqual(s.resistance(), expected, delta=1e-9)

    def test_parallel_tracks_halve_resistance(self):
        s = Synthetic()
        s.pad('A', (0, 0), size=3.0)
        s.pad('B', (20, 0), size=3.0)
        s.track((0, -1), (20, -1), 0.5)
        s.track((0, 1), (20, 1), 0.5)
        self.assertAlmostEqual(s.resistance(), track_r(20, 0.5) / 2, delta=1e-9)


class RasterTests(unittest.TestCase):
    def rect(self, x0, y0, x1, y1, hole=None):
        poly = pcb.SHAPE_POLY_SET()
        poly.NewOutline()
        for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            poly.Append(mm(x), mm(y))
        if hole:
            poly.NewHole()
            hx0, hy0, hx1, hy1 = hole
            for x, y in ((hx0, hy0), (hx0, hy1), (hx1, hy1), (hx1, hy0)):
                poly.Append(mm(x), mm(y), 0, 0)
        return poly

    def test_strip_resistance_matches_sheet_formula(self):
        # 10 x 3 mm sheet at 0.05 mm: large enough to use the iterative solver.
        h = 0.05
        inside, xc, yc = pb.rasterize(self.rect(0, 0, 10, 3), h)
        self.assertEqual(inside.sum(), 200 * 60)
        nw = pb.Network('N', T, RHO)
        ids = -np.ones(inside.shape, dtype=int)
        for iy, ix in zip(*np.nonzero(inside)):
            ids[iy, ix] = nw.node()
        rs = RHO / T
        for iy, ix in zip(*np.nonzero(inside)):
            if ix + 1 < inside.shape[1] and inside[iy, ix + 1]:
                nw.add_edge(ids[iy, ix], ids[iy, ix + 1], rs, {})
            if iy + 1 < inside.shape[0] and inside[iy + 1, ix]:
                nw.add_edge(ids[iy, ix], ids[iy + 1, ix], rs, {})
        cols = np.flatnonzero(inside.any(axis=0))
        left, right = ids[:, cols[0]], ids[:, cols[-1]]
        left, right = left[left >= 0], right[right >= 0]
        for n in left[1:]:
            nw.uf.union(left[0], n)
        for n in right[1:]:
            nw.uf.union(right[0], n)
        nw.ports = {'L': left[0], 'R': right[0]}
        nw.finalize()
        self.assertGreater(nw.n, 4000)
        r = -nw.solve_ports('L', ['R'])['R'][nw.port_index('R')]
        # Centre-to-centre distance between the bus columns is 10 - h.
        self.assertAlmostEqual(r / rs, (10 - h) / 3, delta=1e-6)

    def test_hole_is_excluded(self):
        inside, _, _ = pb.rasterize(self.rect(0, 0, 10, 10, hole=(2, 2, 4, 4)), 0.25)
        self.assertEqual(inside.sum(), 40 * 40 - 8 * 8)


class PartModelTests(unittest.TestCase):
    def test_external_5v_diode_baseline(self):
        # Manager baseline: about 3.69 V after D6 + D8 at 5.00 V / 0.5 A from typical curves.
        after = 5.0 - pb.diode_v('SM4007PL', 0.5, 'typ25') - pb.diode_v('SS14', 0.5, 'typ25')
        self.assertAlmostEqual(after, 3.69, delta=0.06)

    def test_diode_maximum_is_flat_datasheet_limit(self):
        self.assertEqual(pb.diode_v('SM4007PL', 0.3, 'max'), 1.1)

    def test_mosfet_scaling_is_between_25c_and_125c(self):
        for name, m in pb.MOSFET.items():
            r = pb.mosfet_r(name)
            self.assertGreater(r, m['rds25'])
            self.assertLess(r, m['rds25'] * m['ratio125'])

    def test_ptc_hold_screen_flags_pd20_on_200_series(self):
        rows = pb.ptc_screen(pb.PROFILES['base-copper-revised-parts'])
        m2 = {r['rail']: r for r in rows if r['mode'] == 'M2'}
        self.assertFalse(m2['+12V']['pass_40c'])
        self.assertTrue(next(r for r in rows if r['mode'] == 'M1' and r['rail'] == '+12V')['pass_40c'])

    def test_ipc_rise_increases_with_current(self):
        self.assertLess(pb.ipc_rise(1.0, 0.7, T), pb.ipc_rise(2.0, 0.7, T))
        self.assertAlmostEqual(pb.ipc_rise(0.0, 0.7, T), 0.0)


if __name__ == '__main__':
    unittest.main()
