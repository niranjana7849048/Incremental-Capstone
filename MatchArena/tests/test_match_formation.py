
import unittest
from unittest.mock import MagicMock, patch
from types import SimpleNamespace

from dao.match_arena_service_impl import MatchArenaServiceImpl
from entity.matchmaking_strategy import RankedStrategy


class TestMatchFormation(unittest.TestCase):

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_match_forms_with_balanced_teams(self, mock_get_connection):
        connection = MagicMock()
        cursor = MagicMock()

        mock_get_connection.return_value = connection
        connection.cursor.return_value = cursor

        cursor.fetchall.return_value = [
            SimpleNamespace(
                QueueEntryID=101,
                PlayerID=1,
                SkillRating=1000
            ),
            SimpleNamespace(
                QueueEntryID=102,
                PlayerID=2,
                SkillRating=1050
            )
        ]

        cursor.fetchone.return_value = (501,)

        strategy = RankedStrategy(skill_band=100)
        service = MatchArenaServiceImpl(strategy)

        match_id = service.form_match("Chennai")

        self.assertEqual(match_id, 501)

        participant_insert = next(
            call for call in cursor.execute.call_args_list
            if "INSERT INTO MatchParticipant" in call.args[0]
        )

        self.assertEqual(
            participant_insert.args[1],
            (501, 1, 1, 501, 2, 2)
        )

        self.assertEqual(connection.commit.call_count, 1)
        connection.rollback.assert_not_called()
        cursor.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
