
import unittest
from types import SimpleNamespace

from entity.matchmaking_strategy import RankedStrategy


class TestSkillBandBoundaries(unittest.TestCase):

    def test_ranked_strategy_includes_exact_skill_band_boundaries(self):
        strategy = RankedStrategy(skill_band=100)

        test_cases = [
            (900, True),
            (901, True),
            (999, True),
            (1000, True),
            (1099, True),
            (1100, True),
            (1101, False),
            (899, False)
        ]

        for rating, expected in test_cases:
            with self.subTest(rating=rating):
                entries = [
                    SimpleNamespace(player_id=1, skill_rating=1000),
                    SimpleNamespace(player_id=2, skill_rating=rating)
                ]

                compatible = strategy.form_match(entries, 1000)

                player_ids = [entry.player_id for entry in compatible]

                self.assertEqual(2 in player_ids, expected)


if __name__ == "__main__":
    unittest.main()
