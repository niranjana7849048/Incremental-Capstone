
import unittest
from unittest.mock import MagicMock, patch

from dao.match_arena_service_impl import MatchArenaServiceImpl
from entity.matchmaking_strategy import RankedStrategy


class TestMatchResultValidation(unittest.TestCase):

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_invalid_match_ids(self, mock_get_connection):
        mock_get_connection.return_value = MagicMock()

        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        invalid_ids = [0, -1, True, 1.5, "10", None]

        for match_id in invalid_ids:
            with self.subTest(match_id=match_id):
                with self.assertRaisesRegex(
                    ValueError,
                    "Match ID must be a positive integer."
                ):
                    service.submit_match_result(match_id, 1)

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_invalid_winning_team(self, mock_get_connection):
        mock_get_connection.return_value = MagicMock()

        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        invalid_teams = [0, 3, -1, "1", None]

        for winning_team in invalid_teams:
            with self.subTest(winning_team=winning_team):
                with self.assertRaisesRegex(
                    ValueError,
                    "Winning team must be 1 or 2."
                ):
                    service.submit_match_result(501, winning_team)

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_nonexistent_match_is_rejected(self, mock_get_connection):
        connection = MagicMock()
        cursor = MagicMock()

        mock_get_connection.return_value = connection
        connection.cursor.return_value = cursor
        cursor.fetchone.return_value = None

        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        with self.assertRaisesRegex(
            ValueError,
            "Match with ID 9999 does not exist."
        ):
            service.submit_match_result(9999, 1)

        connection.rollback.assert_called_once()
        cursor.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
