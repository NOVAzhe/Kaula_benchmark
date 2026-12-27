"""运行器边界情况与故障注入单元测试（无需编译器）。"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import run


def make_script(tmp, body, name="prog.sh"):
    p = tmp / name
    p.write_text("#!/usr/bin/env bash\n" + body)
    p.chmod(0o755)
    return p


class TestRunOnce(unittest.TestCase):
    def test_valid_zero_and_one(self):
        with tempfile.TemporaryDirectory() as d:
            p = make_script(Path(d),
                'read -r -n1 v\nif [ "$v" = "1" ]; then echo 42; else echo 7; fi\n')
            self.assertEqual(run.run_once(p, 0)[0], 7)
            self.assertEqual(run.run_once(p, 1)[0], 42)

    def test_missing_binary(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                run.run_once(Path(d) / "nope", 0)

    def test_invalid_variant(self):
        with tempfile.TemporaryDirectory() as d:
            p = make_script(Path(d), 'read -r -n1 v\necho 1\n')
            with self.assertRaises(ValueError):
                run.run_once(p, 2)

    def test_nonzero_exit(self):
        with tempfile.TemporaryDirectory() as d:
            p = make_script(Path(d), 'read -r -n1 v\nexit 3\n')
            with self.assertRaises(RuntimeError):
                run.run_once(p, 0)

    def test_empty_stdout(self):
        with tempfile.TemporaryDirectory() as d:
            p = make_script(Path(d), 'read -r -n1 v\n')
            with self.assertRaises(RuntimeError):
                run.run_once(p, 0)

    def test_non_integer_last_line(self):
        with tempfile.TemporaryDirectory() as d:
            p = make_script(Path(d), 'read -r -n1 v\necho nope\n')
            with self.assertRaises(RuntimeError):
                run.run_once(p, 0)

    def test_timeout(self):
        with tempfile.TemporaryDirectory() as d:
            p = make_script(Path(d), 'read -r -n1 v\nsleep 5\necho 1\n')
            with self.assertRaises(RuntimeError):
                run.run_once(p, 0, timeout=0.3)


class TestStats(unittest.TestCase):
    def test_cv_zero_and_positive(self):
        self.assertEqual(run.cv([]), 0.0)
        self.assertEqual(run.cv([5.0, 5.0]), 0.0)
        self.assertGreater(run.cv([1.0, 3.0]), 0.0)


if __name__ == "__main__":
    unittest.main()
