
import unittest
from datetime import datetime, timedelta
from types import SimpleNamespace

from dao.in_memory_analytics import (
    get_players_by_status,
    get_queue_depth_by_region,
    get_long_waiting_players,
    get_top_players
)


class TestInMemoryAnalytics(unittest.TestCase):

    def setUp(self):
        self.now = datetime.now()

        self.players = [
            SimpleNamespace(player_id=1, status="Online", skill_rating=1500),
            SimpleNamespace(player_id=2, status="Offline", skill_rating=1800),
            SimpleNamespace(player_id=3, status="Online", skill_rating=1800)
        ]

        self.entries = [
            SimpleNamespace(
                player_id=1,
                region="Chennai",
                joined_at=self.now - timedelta(minutes=10)
            ),
            SimpleNamespace(
                player_id=2,
                region="Chennai",
                joined_at=self.now - timedelta(minutes=2)
            ),
            SimpleNamespace(
                player_id=3,
                region="Bangalore",
                joined_at=self.now - timedelta(minutes=8)
            )
        ]

    def test_players_by_status(self):
        result = get_players_by_status(self.players, "Online")

        self.assertEqual(
            [player.player_id for player in result],
            [1, 3]
        )

    def test_queue_depth_by_region(self):
        result = get_queue_depth_by_region(self.entries)

        self.assertEqual(result, {
            "Chennai": 2,
            "Bangalore": 1
        })

    def test_long_waiting_players(self):
        result = get_long_waiting_players(
            self.entries,
            self.now,
            timedelta(minutes=5)
        )

        self.assertEqual(
            [entry.player_id for entry in result],
            [1, 3]
        )

    def test_top_players(self):
        result = get_top_players(self.players, 2)

        self.assertEqual(
            [player.player_id for player in result],
            [2, 3]
        )

    def test_empty_players_by_status(self):
        self.assertEqual(
            get_players_by_status([], "Online"),
            []
        )

    def test_empty_queue_depth(self):
        self.assertEqual(get_queue_depth_by_region([]), {})

    def test_empty_long_waiting_players(self):
        self.assertEqual(
            get_long_waiting_players(
                [],
                self.now,
                timedelta(minutes=5)
            ),
            []
        )

    def test_empty_top_players(self):
        self.assertEqual(get_top_players([], 10), [])

    def test_top_players_with_non_positive_limit(self):
        self.assertEqual(get_top_players(self.players, 0), [])
        self.assertEqual(get_top_players(self.players, -1), [])

    def test_tied_ratings_preserve_input_order(self):
        result = get_top_players(self.players, 3)

        self.assertEqual(
            [player.player_id for player in result],
            [2, 3, 1]
        )


if __name__ == "__main__":
    unittest.main()
