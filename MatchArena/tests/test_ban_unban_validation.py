
import unittest
from unittest.mock import MagicMock, patch

from dao.match_arena_service_impl import MatchArenaServiceImpl
from entity.matchmaking_strategy import RankedStrategy


class TestBanUnbanValidation(unittest.TestCase):

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_invalid_ban_player_ids(self, mock_get_connection):
        mock_get_connection.return_value = MagicMock()
        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        invalid_ids = [0, -1, True, 1.5, "10", None]

        for player_id in invalid_ids:
            with self.subTest(player_id=player_id):
                with self.assertRaisesRegex(
                    ValueError,
                    "Player ID must be a positive integer."
                ):
                    service.ban_player(player_id, "7 days", "Violation")

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_empty_ban_details_are_rejected(self, mock_get_connection):
        mock_get_connection.return_value = MagicMock()
        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        invalid_details = [
            ("", "Violation"),
            ("7 days", ""),
            ("   ", "Violation"),
            ("7 days", "   "),
            (None, "Violation"),
            ("7 days", None)
        ]

        for duration, reason in invalid_details:
            with self.subTest(duration=duration, reason=reason):
                with self.assertRaises(ValueError):
                    service.ban_player(1, duration, reason)

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_valid_ban_updates_player_status(self, mock_get_connection):
        connection = MagicMock()
        cursor = MagicMock()

        mock_get_connection.return_value = connection
        connection.cursor.return_value = cursor
        cursor.rowcount = 1

        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        result = service.ban_player(10, "7 days", "Violation")

        self.assertTrue(result)
        cursor.execute.assert_called_once()
        self.assertEqual(
            cursor.execute.call_args.args[1],
            ("Banned", 10)
        )
        connection.commit.assert_called_once()
        cursor.close.assert_called_once()

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_unban_player_not_currently_banned(self, mock_get_connection):
        connection = MagicMock()
        cursor = MagicMock()

        mock_get_connection.return_value = connection
        connection.cursor.return_value = cursor
        cursor.rowcount = 0
        cursor.fetchone.return_value = (10,)

        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        result = service.unban_player(10)

        self.assertFalse(result)
        connection.commit.assert_not_called()
        cursor.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
