"""The reference rules must pass their own checks, and rounds must balance."""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import sparrow_reference as ref


class Reference(unittest.TestCase):
    def setUp(self):
        random.seed(2600)

    def test_rules_scoring_claims_and_solitaire(self):
        ref.self_test()

    def test_scores_total_zero_in_simulated_rounds(self):
        # play_round() also checks after each discard that all 144 tiles are present.
        for levels in (["NORMAL"] * 4, ["HARD"] + ["EASY"] * 3):
            for i in range(20):
                result = ref.play_round(levels, dealer=i % 4)
                self.assertEqual(sum(result["change"]), 0)


if __name__ == "__main__":
    unittest.main()
