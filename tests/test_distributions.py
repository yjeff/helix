import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import helix  # noqa: E402


class DistributionTest(unittest.TestCase):

    def test_triag_duration_is_in_range(self):
        result = helix.Model.from_source("""
HELIX 1
NETWORK
  CREATE(count=1) -> A
  A: ACTIVITY(duration=TRIAG(1.0, 3.0, 5.0)) -> DONE
  DONE: EXIT()
END
""").initialize().run(end=10, seed=7)
        value = result._metric("SYSTEM.TIME")
        self.assertGreaterEqual(value, 1.0)
        self.assertLessEqual(value, 5.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
