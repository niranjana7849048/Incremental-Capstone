
import unittest
from unittest.mock import MagicMock, patch
from types import SimpleNamespace

from dao.match_arena_service_impl import MatchArenaServiceImpl
from entity.matchmaking_strategy import RankedStrategy
from exception.player_banned_error import PlayerBannedError


class TestBannedPlayer(unittest.TestCase):

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_banned_player_cannot_join_queue(self, mock_get_connection):
        connection = MagicMock()
        cursor = MagicMock()

        mock_get_connection.return_value = connection
        connection.cursor.return_value = cursor

        cursor.fetchone.return_value = SimpleNamespace(
            PlayerID=10,
            SkillRating=1200,
            Status="Banned"
        )

        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        with self.assertRaisesRegex(
            PlayerBannedError,
            "Player with ID 10 is banned."
        ):
            service.enqueue_player(10, "Chennai")

        executed_queries = [
            call.args[0]
            for call in cursor.execute.call_args_list
        ]

        self.assertFalse(
            any("INSERT INTO MatchmakingQueue" in query
                for query in executed_queries)
        )

        connection.commit.assert_not_called()
        connection.rollback.assert_called_once()
        cursor.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
