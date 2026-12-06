import importlib.util
from pathlib import Path
import sys
import unittest

path = Path(__file__).resolve().parents[1] / 'telegram_13_5_line_merge.py'
spec = importlib.util.spec_from_file_location('telegram_13_5_line_merge', path)
mod = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = mod
spec.loader.exec_module(mod)


class ConservativeMergeTests(unittest.TestCase):
    def test_adjacent_edits(self):
        base = b'a\nb\nc\nd\n'
        self.assertEqual(mod.merge(base, b'a\nB\nc\nd\n', b'a\nb\nC\nd\n'), b'a\nB\nC\nd\n')

    def test_same_line_conflict(self):
        base = b'a\nb\nc\n'
        self.assertIsNone(mod.merge(base, b'a\nlocal\nc\n', b'a\nremote\nc\n'))

    def test_boundary_insertion_conflict(self):
        base = b'a\nb\nc\n'
        self.assertIsNone(mod.merge(base, b'a\nextra\nb\nc\n', b'a\nB\nc\n'))

    def test_identical_edit(self):
        self.assertEqual(mod.merge(b'a\nb\n', b'A\nb\n', b'A\nb\n'), b'A\nb\n')

    def test_disjoint_insertion_and_deletion(self):
        base = b'a\nb\nc\nd\ne\n'
        self.assertEqual(mod.merge(base, b'x\na\nb\nc\nd\ne\n', b'a\nb\nc\ne\n'), b'x\na\nb\nc\ne\n')

    def test_no_final_newline(self):
        self.assertEqual(mod.merge(b'a\nb\nc', b'A\nb\nc', b'a\nb\nC'), b'A\nb\nC')

    def test_binary(self):
        self.assertIsNone(mod.merge(b'\x00a', b'\x00b', b'\x00c'))


if __name__ == '__main__':
    unittest.main()
