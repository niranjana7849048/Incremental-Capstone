
import unittest
from unittest.mock import MagicMock, patch
from types import SimpleNamespace

from dao.match_arena_service_impl import MatchArenaServiceImpl
from entity.matchmaking_strategy import RankedStrategy


class TestInsufficientPlayers(unittest.TestCase):

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_match_not_formed_when_only_one_player_exists(self, mock_get_connection):
        connection = MagicMock()
        cursor = MagicMock()

        mock_get_connection.return_value = connection
        connection.cursor.return_value = cursor

        cursor.fetchall.return_value = [
            SimpleNamespace(
                QueueEntryID=101,
                PlayerID=1,
                SkillRating=1000
            )
        ]

        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        match_id = service.form_match("Chennai")

        self.assertIsNone(match_id)

        executed_queries = [
            call.args[0]
            for call in cursor.execute.call_args_list
        ]

        self.assertFalse(
            any("INSERT INTO Matche" in query for query in executed_queries)
        )

        self.assertFalse(
            any("INSERT INTO MatchParticipant" in query for query in executed_queries)
        )

        self.assertFalse(
            any("DELETE FROM MatchmakingQueue" in query for query in executed_queries)
        )

        connection.commit.assert_not_called()
        connection.rollback.assert_called_once()
        cursor.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
