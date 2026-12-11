"""Check geometry and registration independently of the viewer."""
import hashlib
import math
import unittest

from extract import ROOT, extract, read_board, read_wrl


class Preview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = extract()
        board = read_board(ROOT / 'zudo-bus.kicad_pcb')
        cls.footprints = {fp.props['Reference']: fp for fp in board.footprints}

    def test_source_and_outline(self):
        for path, digest in self.data['inputs'].items():
            self.assertTrue((ROOT / path).resolve().is_relative_to(ROOT))
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest)
        self.assertEqual(self.data['bounds'], (-3, 0, 200, 39))
        self.assertEqual(self.data['thickness'], 1.6)
        for y in [2, 4, 35, 37]:
            self.assertIn((190, y), self.data['outline'])
        self.assertEqual(len(self.data['holes']), 150 + self.data['counts']['via'])
        self.assertEqual([l['layer'] for l in self.data['copper']], ['F.Cu', 'B.Cu'])
        for layer in self.data['copper']:
            for primitive in ['path', 'circle']:
                self.assertIn('<'+primitive, layer['svg'])
        self.assertEqual(sum(l['svg'].count('<polygon') for l in self.data['copper']), 35)

    def test_model_registration(self):
        self.assertEqual(len(self.data['parts']), 49)
        self.assertEqual(sum(p['id']=='C4749189' for p in self.data['parts']), 8)
        for p in self.data['parts']:
            with self.subTest(ref=p['ref']):
                fp = self.footprints[p['ref']]
                self.assertEqual((p['x'],p['y'],p['rotation']), (fp.x,fp.y,fp.rot))
                dx, dy, dz = p['offset']
                a = math.radians(p['modelRotation'])
                points = [(dx+x*math.cos(a)-y*math.sin(a), dy+x*math.sin(a)+y*math.cos(a), z+dz)
                          for mesh in self.data['models'][p['name']] for x,y,z in mesh['points']]
                bottom = min(z for x,y,z in points)
                if fp.pads[0].drill:
                    tips = [(x,y) for x,y,z in points if z < bottom+.03]
                    for pad in fp.pads:
                        near = [(x,y) for x,y in tips if math.hypot(x-pad.x,y+pad.y)<pad.drill/2]
                        self.assertTrue(near)
                        x,y = zip(*near)
                        self.assertAlmostEqual((min(x)+max(x))/2, pad.x, delta=.01)
                        self.assertAlmostEqual((min(y)+max(y))/2, -pad.y, delta=.01)
                else:
                    self.assertAlmostEqual(bottom, 0, delta=.001)
                    for pad in fp.pads:
                        self.assertTrue(any(abs(x-pad.x)<max(pad.w,pad.h)/2 and
                                            abs(y+pad.y)<max(pad.w,pad.h)/2 and z<.2
                                            for x,y,z in points))
                if p['id']=='C305825':
                    self.assertAlmostEqual(max(z for x,y,z in points), 8.89, delta=.001)
                    self.assertAlmostEqual(bottom, -3.81, delta=.001)

    def test_cover_registration(self):
        points=self.data['cover']
        for i, limits in enumerate([(177.5,202),(-36.6,-2.4),(-3.1,11.9)]):
            self.assertAlmostEqual(min(points[i::3]),limits[0],delta=.001)
            self.assertAlmostEqual(max(points[i::3]),limits[1],delta=.001)
        self.assertEqual(self.data['travel'],30)

    def test_unsupported_models(self):
        for source in ['', 'Inline { url "external" }', 'Transform {}']:
            with self.assertRaises(ValueError):
                read_wrl(source)


if __name__ == '__main__':
    unittest.main()
