"""Check geometry and registration independently of the viewer."""
import hashlib
import json
import math
import unittest

from extract import HERE, ROOT, extract, read_board, read_wrl, silkscreen


class Preview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = extract()
        board = read_board(ROOT / 'zudo-bus.kicad_pcb')
        cls.board = board
        cls.expected = json.loads((ROOT / 'manufacturing/population.json').read_text())['current']
        cls.footprints = {fp.props['Reference']: fp for fp in board.footprints}

    def test_source_and_outline(self):
        for path, digest in self.data['inputs'].items():
            self.assertTrue((ROOT / path).resolve().is_relative_to(ROOT))
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest)
        width, height = self.expected['outline_mm']
        left, top = self.expected['outline_origin_mm']
        right, bottom = left + width, top + height
        self.assertEqual(self.data['bounds'], (left, top, right, bottom))
        self.assertEqual(self.data['thickness'], 1.6)
        self.assertEqual(sorted(set(self.data['outline'])), [(left, top), (left, bottom), (right, top), (right, bottom)])
        self.assertEqual(len(self.data['holes']), sum(bool(pad.drill) for fp in self.board.footprints for pad in fp.pads) + self.data['counts']['via'])
        self.assertEqual(len(self.data['cutouts']), 3)
        self.assertEqual([l['layer'] for l in self.data['copper']], ['F.Cu', 'B.Cu'])
        for layer in self.data['copper']:
            self.assertEqual(len(layer['vias']), self.data['counts']['via'])
            self.assertGreaterEqual(len(layer['pads']), sum(pad.kind == 'thru_hole' for fp in self.board.footprints
                                                            for pad in fp.pads))
        self.assertGreater(self.data['counts']['filled_polygon'], 0)
        self.assertEqual(sum(len(l['polygons']) for l in self.data['copper']), self.data['counts']['filled_polygon'])
        self.assertEqual(sum(len(l['lines']) for l in self.data['copper']), self.data['counts']['segment'])

    def test_silkscreen(self):
        cache = json.loads((HERE / 'stock/silkscreen.json').read_text())
        with self.assertRaisesRegex(ValueError, 'silkscreen.py'):
            silkscreen(cache, 'another board')
        self.assertEqual([s['layer'] for s in self.data['silkscreen']], ['F.SilkS', 'B.SilkS'])
        x0, y0, x1, y1 = self.data['bounds']
        for face in self.data['silkscreen']:
            self.assertTrue(face['shapes'])
            corners = set()
            for shape in face['shapes']:
                for ring in shape:
                    self.assertGreaterEqual(len(ring), 6)
                    self.assertEqual(len(ring) % 2, 0)
                    for x, y in zip(ring[::2], ring[1::2]):
                        self.assertTrue(x0 <= x <= x1 and y0 <= y <= y1)
                        corners.add((x, y))
            # Ink inside a drill means the artwork was not clipped at the openings.
            for hx, hy, w, h, _ in self.data['holes']:
                radius = min(w, h) / 2 - .02
                self.assertFalse(any(math.hypot(x - hx, y - hy) < radius for x, y in corners))

    def test_model_registration(self):
        self.assertEqual(len(self.data['parts']), self.expected['fitted_parts'])
        self.assertEqual(sum(p['id']=='C4749189' for p in self.data['parts']), 12)
        for p in self.data['parts']:
            with self.subTest(ref=p['ref']):
                fp = self.footprints[p['ref']]
                self.assertEqual((p['x'],p['y'],p['rotation']), (fp.x,fp.y,fp.rot))
                dx, dy, dz = p['offset']
                a = math.radians(p['modelRotation'])
                points = [(dx+x*math.cos(a)-y*math.sin(a), dy+x*math.sin(a)+y*math.cos(a), z+dz)
                          for mesh in self.data['models'][p['name']] for x,y,z in mesh['points']]
                bottom = min(z for x,y,z in points)
                pads = fp.pads
                if fp.edges:
                    # Reverse-mount LED: the pads carry the substrate and the lens reaches into the cutout.
                    self.assertTrue(-1.6 < bottom < -.5)
                    for x, y, z in points:
                        if z < -.001:
                            corner = math.hypot(max(abs(x) - .5, 0), max(abs(y) - .75, 0))
                            self.assertLess(corner, .5 - .2, 'lens too close to the 2.0 x 2.5 mm cutout with 0.5 mm corners')
                elif pads[0].drill:
                    tips = [(x,y) for x,y,z in points if z < bottom+.03]
                    for pad in pads:
                        near = [(x,y) for x,y in tips if math.hypot(x-pad.x,y+pad.y)<pad.drill/2]
                        self.assertTrue(near)
                        x,y = zip(*near)
                        self.assertAlmostEqual((min(x)+max(x))/2, pad.x, delta=.01)
                        self.assertAlmostEqual((min(y)+max(y))/2, -pad.y, delta=.01)
                if not pads[0].drill:
                    if not fp.edges:
                        self.assertAlmostEqual(bottom, 0, delta=.001)
                    for pad in pads:
                        self.assertTrue(any(abs(x-pad.x)<max(pad.w,pad.h)/2 and
                                            abs(y+pad.y)<max(pad.w,pad.h)/2 and z<.2
                                            for x,y,z in points))

    def test_unsupported_models(self):
        for source in ['', 'Inline { url "external" }', 'Transform {}']:
            with self.assertRaises(ValueError):
                read_wrl(source)


if __name__ == '__main__':
    unittest.main()
