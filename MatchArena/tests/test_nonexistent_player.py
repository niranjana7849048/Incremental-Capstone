
import unittest
from unittest.mock import MagicMock, patch

from dao.match_arena_service_impl import MatchArenaServiceImpl
from entity.matchmaking_strategy import RankedStrategy
from exception.player_not_found_error import PlayerNotFoundError


class TestNonexistentPlayer(unittest.TestCase):

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_nonexistent_player_raises_exception(self, mock_get_connection):
        connection = MagicMock()
        cursor = MagicMock()

        mock_get_connection.return_value = connection
        connection.cursor.return_value = cursor
        cursor.fetchone.return_value = None

        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        with self.assertRaisesRegex(
            PlayerNotFoundError,
            "Player with ID 9999 does not exist."
        ):
            service.enqueue_player(9999, "Chennai")

        executed_queries = [
            call.args[0] for call in cursor.execute.call_args_list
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
