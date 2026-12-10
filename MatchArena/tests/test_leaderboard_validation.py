
import unittest
from unittest.mock import MagicMock, patch

from dao.match_arena_service_impl import MatchArenaServiceImpl
from entity.matchmaking_strategy import RankedStrategy


class TestLeaderboardValidation(unittest.TestCase):

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_invalid_top_n_values(self, mock_get_connection):
        mock_get_connection.return_value = MagicMock()

        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        invalid_values = [0, -1, True, 1.5, "10", None]

        for top_n in invalid_values:
            with self.subTest(top_n=top_n):
                with self.assertRaisesRegex(
                    ValueError,
                    "Top N must be a positive integer."
                ):
                    service.get_leaderboard_snapshot("Chennai", top_n)

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_empty_region_is_rejected(self, mock_get_connection):
        mock_get_connection.return_value = MagicMock()

        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        invalid_regions = ["", "   ", None, 123]

        for region in invalid_regions:
            with self.subTest(region=region):
                with self.assertRaisesRegex(
                    ValueError,
                    "Region cannot be empty."
                ):
                    service.get_leaderboard_snapshot(region, 10)

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_valid_request_returns_leaderboard_rows(self, mock_get_connection):
        connection = MagicMock()
        cursor = MagicMock()

        mock_get_connection.return_value = connection
        connection.cursor.return_value = cursor
        cursor.fetchall.return_value = [
            (1, "PlayerOne", "Chennai", 1500, None),
            (2, "PlayerTwo", "Chennai", 1400, None)
        ]

        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        result = service.get_leaderboard_snapshot(" Chennai ", 10)

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0][3], 1500)
        self.assertEqual(result[1][3], 1400)

        cursor.execute.assert_called_once()
        self.assertEqual(cursor.execute.call_args.args[1], (10, "Chennai"))
        cursor.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
