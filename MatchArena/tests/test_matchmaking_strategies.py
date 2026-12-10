
import unittest
from types import SimpleNamespace

from entity.matchmaking_strategy import RankedStrategy, CasualStrategy


class TestMatchmakingStrategies(unittest.TestCase):

    def setUp(self):
        self.queue_entries = [
            SimpleNamespace(player_id=1, skill_rating=1000),
            SimpleNamespace(player_id=2, skill_rating=1150),
            SimpleNamespace(player_id=3, skill_rating=1250)
        ]

    def test_ranked_strategy_uses_strict_skill_band(self):
        strategy = RankedStrategy(skill_band=100)

        matches = strategy.form_match(
            self.queue_entries,
            target_skill_rating=1000
        )

        self.assertEqual(
            [entry.player_id for entry in matches],
            [1]
        )

    def test_casual_strategy_uses_looser_skill_band(self):
        strategy = CasualStrategy(skill_band=200)

        matches = strategy.form_match(
            self.queue_entries,
            target_skill_rating=1000
        )

        self.assertEqual(
            [entry.player_id for entry in matches],
            [1, 2]
        )

    def test_both_strategies_use_same_interface(self):
        strategies = [
            RankedStrategy(skill_band=100),
            CasualStrategy(skill_band=200)
        ]

        for strategy in strategies:
            with self.subTest(strategy=type(strategy).__name__):
                matches = strategy.form_match(
                    self.queue_entries,
                    target_skill_rating=1000
                )

                self.assertIsInstance(matches, list)


if __name__ == "__main__":
    unittest.main()
