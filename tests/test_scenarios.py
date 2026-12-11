"""Each scenario uses a fresh ledger. Run as a module to export actual transcripts."""
import json
import platform
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from src.dialogue import respond
from src.store import connect

# Expected fragments express independent acceptance criteria for each turn.
CASES = [
    ("Compatible batch", [("Can we release B101?", "PASS | B101"), ("release", "PENDING | B101"),
                          ("status", "B101 unreleased"), ("confirm", "No release pending")]),
    ("Confirmed release", [("release", "Which batch?"), ("B101", "PENDING | B101"),
                           ("confirm", "SIMULATED RELEASE | B101"), ("status", "B101 released"),
                           ("release", "already released")]),
    ("Mixed glaze load", [("check B102", "G3 incompatible"), ("release", "BLOCKED | B102"),
                          ("status", "B102 unreleased")]),
    ("Profile excursion", [("release B103", "peak 1021 C outside 990-1010 C; hold 8 min outside 9-11 min"),
                           ("confirm", "No release pending"), ("status", "B103 unreleased")]),
    ("Incomplete record", [("check B104", "missing ramp"), ("record ramp 105 C/h", "SAVED | B104"),
                           ("release", "PENDING | B104"), ("confirm", "SIMULATED RELEASE | B104")]),
    ("Input recovery", [("check B104", "missing ramp"), ("record ramp nan C/h", "FAILED"),
                        ("record ramp 105 min", "CLARIFY"), ("status", "missing ramp"),
                        ("record ramp 100 C/h", "SAVED")]),
    ("Unknown batch", [("check B101", "PASS"), ("release B999", "Unknown batch"),
                       ("release", "Which batch?"), ("B102", "BLOCKED | B102")]),
    ("Cancellation", [("release B101", "PENDING"), ("cancel", "cleared"), ("confirm", "No release pending"),
                      ("show the status of B101", "B101 unreleased")]),
    ("Locked observation", [("record peak 1000 C for B103", "locked"), ("check", "peak 1021 C outside")]),
    ("Unsupported request", [("fire the kiln", "CLARIFY"), ("confirm", "No release pending")]),
]


def evaluate():
    runs = []
    for title, script in CASES:
        with closing(connect(":memory:")) as db:
            turns = []
            for message, expected in script:
                actual = respond(db, "studio", message)
                turns.append(dict(user=message, expected=expected, actual=actual, passed=expected in actual))
            runs.append(dict(title=title, turns=turns))
    return runs


class CoordinatorTests(unittest.TestCase):
    def test_dialogues(self):
        for run in evaluate():
            for turn in run["turns"]:
                with self.subTest(case=run["title"], message=turn["user"]):
                    self.assertTrue(turn["passed"], turn)

    def test_sessions_and_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger.db"
            with closing(connect(path)) as db:
                self.assertIn("PENDING", respond(db, "one", "release B101"))
                self.assertIn("No release pending", respond(db, "two", "confirm"))
            with closing(connect(path)) as db:
                self.assertIn("SIMULATED RELEASE", respond(db, "one", "confirm"))
            with closing(connect(path)) as db:
                self.assertIn("B101 released", respond(db, "two", "status B101"))

    def test_failed_commit(self):
        with closing(connect(":memory:")) as db:
            respond(db, "one", "release B101")
            db.execute("""CREATE TRIGGER fail BEFORE UPDATE OF released ON batches
                          BEGIN SELECT RAISE(ABORT, 'injected failure'); END""")
            self.assertIn("FAILED", respond(db, "one", "confirm"))
            self.assertEqual(db.execute("SELECT released FROM batches WHERE id='B101'").fetchone()[0], 0)


if __name__ == "__main__":
    print(json.dumps(dict(python=platform.python_version(), sqlite=sqlite3.sqlite_version,
                          scenarios=evaluate()), indent=2))
