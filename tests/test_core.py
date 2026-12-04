import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gitoracle.core import consult, card

ENV = {**os.environ, "GIT_AUTHOR_NAME": "T", "GIT_AUTHOR_EMAIL": "t@t.t",
       "GIT_COMMITTER_NAME": "T", "GIT_COMMITTER_EMAIL": "t@t.t"}


def make_repo(path: str) -> str:
    os.makedirs(path)
    subprocess.run(["git", "init", "-q", "-b", "main", path], check=True, env=ENV)
    commits = [
        ("2026-01-01T02:00:00+07:00", "feat: add parser engine"),
        ("2026-01-02T02:30:00+07:00", "fix: parser broke on empty input"),
        ("2026-01-03T03:00:00+07:00", "feat: parser handles streams"),
    ]
    for when, msg in commits:
        with open(os.path.join(path, "code.py"), "a") as fh:
            fh.write("x = 1\n")
        env = {**ENV, "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when}
        subprocess.run(["git", "-C", path, "add", "-A"], check=True, env=env)
        subprocess.run(["git", "-C", path, "commit", "-q", "-m", msg], check=True, env=env)
    return path


class OracleTest(unittest.TestCase):
    def test_stats_from_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            o = consult(make_repo(os.path.join(tmp, "r")))
            self.assertEqual(o.commits, 3)
            self.assertEqual(o.active_days, 3)
            self.assertEqual(o.longest_streak, 3)
            self.assertIn(o.peak_hour, (2, 3))
            self.assertEqual(o.mantra, "parser")
            self.assertEqual(o.nemesis_file, "code.py")
            self.assertAlmostEqual(o.fix_ratio, 33.3, places=0)

    def test_fortune_is_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = make_repo(os.path.join(tmp, "r"))
            self.assertEqual(consult(p).fortune, consult(p).fortune)
            self.assertTrue(consult(p).fortune)

    def test_card_renders(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = card(consult(make_repo(os.path.join(tmp, "r"))))
            self.assertIn("GIT ORACLE", text)
            self.assertIn("Fortune:", text)


if __name__ == "__main__":
    unittest.main()
