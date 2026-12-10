
import unittest
from unittest.mock import MagicMock, patch
from types import SimpleNamespace

from dao.match_arena_service_impl import MatchArenaServiceImpl
from entity.matchmaking_strategy import RankedStrategy


class TestEnqueueValidation(unittest.TestCase):

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_invalid_player_ids(self, mock_get_connection):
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
                    service.enqueue_player(player_id, "Chennai")

        mock_get_connection.assert_called_once()

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_empty_region(self, mock_get_connection):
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
                    service.enqueue_player(1, region)

        mock_get_connection.assert_called_once()

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_region_is_trimmed(self, mock_get_connection):
        connection = MagicMock()
        cursor = MagicMock()

        mock_get_connection.return_value = connection
        connection.cursor.return_value = cursor

        cursor.fetchone.side_effect = [
            SimpleNamespace(
                PlayerID=1,
                SkillRating=1000,
                Status="Online"
            ),
            (101,)
        ]
        cursor.fetchone.side_effect = [
            SimpleNamespace(
                PlayerID=1,
                SkillRating=1000,
                Status="Online"
            )
        ]

        cursor.execute.return_value.fetchone.return_value = (101,)

        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )
        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        result = service.enqueue_player(1, " Chennai ")

        self.assertEqual(result, 101)

        insert_call = next(
            call for call in cursor.execute.call_args_list
            if "INSERT INTO MatchmakingQueue" in call.args[0]
        )

        self.assertEqual(
            insert_call.args[1],
            (1, "Chennai", 1000, "Waiting")
        )

        connection.commit.assert_called_once()
        cursor.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
