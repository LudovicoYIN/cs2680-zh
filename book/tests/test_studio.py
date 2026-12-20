"""Test the student path in a private copy, never touching the user's answers."""
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


class Studio(unittest.TestCase):
    def test_student(self):
        source = Path(__file__).resolve().parents[1] / "studio"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lab = root / "book" / "studio"
            shutil.copytree(source, lab, ignore=shutil.ignore_patterns("__pycache__"))
            work = root / "my-course" / "studio"

            def run(*args, ok=True):
                p = subprocess.run([sys.executable, "-B", str(lab / "lab.py"), *args],
                                   cwd=root, capture_output=True)
                self.assertEqual(p.returncode == 0, ok, p.stderr)
                return p.stdout

            run("start")
            modules = ["agent", "grade", "tiny", "decode", "serve"]
            self.assertEqual(sorted(f.stem for f in work.glob("*.py")), sorted(modules))
            for n, (name, blanks) in enumerate(zip(modules, [2, 2, 2, 3, 3]), 1):
                starter = work / (name + ".py")
                empty = starter.read_text(encoding="utf8")
                self.assertEqual(empty.count("raise NotImplementedError"), blanks)
                self.assertNotIn("# END", empty)
                run("check", str(n), ok=False)
                reference = (lab / starter.name).read_text(encoding="utf8")
                answers = iter(re.findall(r"(?ms)^( +)# TODO\n(.*?)^\1# END$", reference))
                filled = re.sub(r"(?m)^ +# TODO\n +raise NotImplementedError.*$",
                                lambda _: next(answers)[1].rstrip(), empty)
                starter.write_text(filled, encoding="utf8")
                self.assertIn(f"PASS {n}".encode(), run("check", str(n)))
            note = work / "agent.py"
            note.write_text("# my solution\n" + note.read_text(encoding="utf8"), encoding="utf8")
            before = note.read_bytes()
            run("start")
            self.assertEqual(note.read_bytes(), before)
            personal_run = subprocess.check_output([sys.executable, "-B", str(lab/"mini.py"), "--student"], cwd=root)
            self.assertEqual(json.loads(personal_run)["cached"]["success"], .5)
            self.assertEqual(run("check").count(b"PASS"), 5)
            self.assertEqual(run("demo").count(b"PASS"), 5)

    def test_measurements(self):
        data = Path(__file__).resolve().parents[1] / "studio" / "sample.jsonl"
        rows = [json.loads(line) for line in data.read_text().splitlines()]
        self.assertEqual([r["cache"] for r in rows], [False, True])
        for r in rows:
            self.assertEqual(r["output"], [4, 0, 0, 0])
            self.assertEqual(r["rows"], 6 if r["cache"] else 18)
            ms = sorted(r["ms"])
            self.assertEqual(len(ms), 20)
            self.assertGreater(ms[0], 0)
            values = [ms[9], ms[18], 80000 / sum(ms)]
            self.assertTrue(all(math.isclose(a, b) for a, b in zip(values, r["p50_p95_tok_s"])))


if __name__ == "__main__":
    unittest.main()
