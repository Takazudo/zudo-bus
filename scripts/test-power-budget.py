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


class PeakSelectionTests(unittest.TestCase):
    def test_roundoff_cannot_move_a_tied_hotspot(self):
        mask = np.array([False, True, True])
        for delta in [-1e-12, 1e-12, 1e-5]:
            rises = np.array([100., 12., 12. + delta])
            selected = pb.hottest_index(rises, mask)
            self.assertEqual(selected, 2 if delta > 1e-9 else 1)
            summary = {}
            pb._merge(summary, [dict(net='n', kind='via', rise_k=rises[k], case=k)
                                for k in (1, 2)])
            self.assertEqual(summary['n']['via']['case'], selected)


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


class R3RegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        archive = pb.ROOT / 'manufacturing/jlcpcb/2026-12-11-r3/source/zudo-bus.kicad_pcb'
        cls.copper = pb.run('r4', archive)['copper']

    def test_farthest_voltage_losses(self):
        for label, mode, kind, rail, mv in (
            ('2oz', 'M1', 'screw', '+12V', 116.2),
            ('2oz', 'M1', 'faston', '+12V', 167.0),
            ('1oz', 'M1', 'screw', '+12V', 200.6),
            ('1oz', 'M1', 'faston', '+12V', 302.1),
            ('2oz', 'M2-T', 'screw', '+12V', 194.1),
            ('2oz', 'M2-T', 'screw', '-12V', 198.7),
        ):
            with self.subTest(label=label, mode=mode, kind=kind, rail=rail):
                rows = self.copper[label]['modes'][mode][kind]['magnitude']
                self.assertAlmostEqual(rows['farthest'][rail]['total_v'] * 1000, mv, delta=0.2)

    def test_all_headers_and_distributed_loads(self):
        cases = {*pb.ARCHIVED_HEADERS, 'equal'}
        for data in self.copper.values():
            for kind in ('screw', 'faston'):
                for name in (*pb.MODES, *pb.FAULTS):
                    screens = data['screens'][name][kind]
                    self.assertEqual(set(screens), cases)
                    for case, screen in screens.items():
                        self.assertIn('GND', {r['net'] for r in screen['elements']})
                        if name in pb.FAULTS:
                            self.assertEqual(screen['return_a'], pb.FAULTS[name])
                            losses = [screen['single_rail_losses']]
                        else:
                            mode = data['modes'][name][kind]
                            losses = [mode[ret][case] for ret in ('magnitude', 'signed')]
                        for rows in losses:
                            self.assertEqual(set(rows), set(pb.RAILS))
                            for row in rows.values():
                                if case != 'equal':
                                    self.assertEqual(row['header'], case)
                                self.assertAlmostEqual(row['total_v'], row['copper_v'] + row['parts_v'] + row['return_v'])

    def test_intermediate_negative_rail_branches(self):
        data = self.copper['2oz']
        fault = next(name for name, amps in pb.FAULTS.items() if amps == 3.0)
        worst = data['faults'][fault]['-12V rail']['via']
        self.assertAlmostEqual(worst['rise_k'], 55.2, delta=0.1)
        for kind in ('screw', 'faston'):
            screens = data['screens'][fault][kind]
            for header, rise in [('J101', 55.2), ('J102', 55.2), ('J103', 55.2), ('J104', 11.4)]:
                via = next(r for r in screens[header]['elements'] if r['kind'] == 'via' and r['net'] == '-12V rail')
                self.assertAlmostEqual(via['rise_k'], rise, delta=0.1)

    def test_full_current_vias(self):
        expected = {
            '+12V rail': {(43.8, 17.4), (79.75, 23.7), (115.61, 17.33), (115.6, 23.8), (151.35, 23.9)},
            '-12V rail': {(56.4, 18.3), (92.9, 18.3), (128.9, 18.3)},
            '+5V rail': {(41.782675, 16.20302), (44.93, 15.05), (50.32, 16.37), (82.87, 16.4), (146.43, 16.4)},
        }
        for net, coords in expected.items():
            current = pb.MODES['M1']['current'][net.split()[0]]
            screens = self.copper['2oz']['screens']['M1']['screw']
            full = {tuple(v['at']) for header in pb.ARCHIVED_HEADERS for row in screens[header]['elements']
                    if row['kind'] == 'via' and row['net'] == net for v in row['branches']
                    if math.isclose(v['current_a'], current, abs_tol=1e-6)}
            self.assertFalse(coords - full, (net, coords - full))


class CurrentBoardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = pb.run('revised')

    def test_twelve_headers_and_both_inputs(self):
        self.assertEqual(self.data['headers'], [f'J{i}' for i in range(101, 113)])
        self.assertEqual(self.data['inputs'], ['left', 'right'])
        for copper in self.data['copper'].values():
            for mode in (*pb.MODES, *pb.FAULTS):
                for kind in self.data['inputs']:
                    self.assertEqual(set(copper['screens'][mode][kind]), {*pb.HEADERS, 'equal'})

    def test_pd15_and_pd20_loss_at_every_header(self):
        for mode in pb.MODES:
            for kind in self.data['inputs']:
                for case, rows in self.data['copper']['2oz']['modes'][mode][kind]['magnitude'].items():
                    for rail, row in rows.items():
                        with self.subTest(mode=mode, kind=kind, case=case, rail=rail):
                            self.assertLess(row['total_v'], .2)

    def test_chained_pair_adds_the_first_board_and_link(self):
        chain = self.data['copper']['2oz']['chain']
        for mode in pb.MODES:
            for kind in self.data['inputs']:
                for rail, row in chain[mode][kind].items():
                    self.assertGreater(row['first_board_v'], 0)
                    self.assertAlmostEqual(row['bus_v'], row['first_board_v'] + row['second_board_v'])
                    self.assertAlmostEqual(row['total_v'], row['bus_v'] + row['link_v'])
        self.assertLess(max(r['total_v'] for k in chain['M1'].values() for r in k.values()), .2)
        self.assertGreater(max(r['total_v'] for k in chain['M2'].values() for r in k.values()), .2)


if __name__ == '__main__':
    unittest.main()
