
import unittest
from unittest.mock import MagicMock, patch

from dao.match_arena_service_impl import MatchArenaServiceImpl
from entity.matchmaking_strategy import RankedStrategy


class TestMatchValidation(unittest.TestCase):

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
                    service.form_match(region)

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_missing_strategy_is_rejected(self, mock_get_connection):
        mock_get_connection.return_value = MagicMock()

        service = MatchArenaServiceImpl()

        with self.assertRaisesRegex(
            ValueError,
            "A matchmaking strategy must be configured."
        ):
            service.form_match("Chennai")

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_region_is_trimmed(self, mock_get_connection):
        connection = MagicMock()
        cursor = MagicMock()

        mock_get_connection.return_value = connection
        connection.cursor.return_value = cursor
        cursor.fetchall.return_value = []

        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        result = service.form_match(" Chennai ")

        self.assertIsNone(result)

        select_call = next(
            call for call in cursor.execute.call_args_list
            if "FROM MatchmakingQueue" in call.args[0]
        )

        self.assertEqual(select_call.args[1], ("Chennai", "Waiting"))
        connection.rollback.assert_called_once()
        cursor.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
