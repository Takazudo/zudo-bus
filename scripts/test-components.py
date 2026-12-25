#!/usr/bin/env python3
"""Exercise component-audit failure detection without changing project files."""
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

import pcbnew as pcb

MODULE_PATH = Path(__file__).with_name('components.py')
spec = importlib.util.spec_from_file_location('components', MODULE_PATH)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
PROJECT = audit.ROOT

class ComponentAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='zudo-bus-audit-test-')
        self.root = Path(self.temp.name)
        for name in ['zudo-bus.kicad_pcb', 'zudo-bus.kicad_sch', 'in-out.kicad_sch', 'rail.kicad_sch', 'zudo-bus.kicad_pro', 'sym-lib-table', 'fp-lib-table']:
            shutil.copyfile(PROJECT/name,self.root/name)
        for name in ['symbols','footprints']:
            (self.root/name).symlink_to(PROJECT/name,target_is_directory=True)
        (self.root/'components').mkdir()
        for name in ['review-notes.json','sources.json']:
            shutil.copyfile(PROJECT/'components'/name,self.root/'components'/name)
        (self.root/'components/sources').symlink_to(PROJECT/'components/sources',target_is_directory=True)
        audit.ROOT = self.root

    def tearDown(self):
        audit.ROOT = PROJECT
        self.temp.cleanup()

    def test_wrong_header_net_is_rejected(self):
        path=self.root/'zudo-bus.kicad_pcb'
        board=pcb.LoadBoard(str(path))
        header=next(f for f in board.GetFootprints() if f.GetReference()=='J101')
        pad=next(p for p in header.Pads() if p.GetNumber()=='1')
        ground=next(p.GetNet() for p in header.Pads() if p.GetNetname()=='GND')
        pad.SetNet(ground)
        pcb.SaveBoard(str(path),board)
        with self.assertRaisesRegex(AssertionError,r'J101\.1: net mismatch'):
            audit.inventory()

    def test_source_hash_corruption_is_rejected(self):
        groups=audit.inventory()
        path=self.root/'components/sources.json'
        sources=json.loads(path.read_text())
        sources['C125107']['sha256']='0'*64
        path.write_text(json.dumps(sources))
        with self.assertRaisesRegex(AssertionError,'source hash mismatch'):
            audit.outputs(groups)

    def test_missing_part_research_is_rejected(self):
        groups=audit.inventory()
        del groups['C4749189']
        with self.assertRaises(AssertionError):
            audit.outputs(groups)

if __name__=='__main__':
    unittest.main()
