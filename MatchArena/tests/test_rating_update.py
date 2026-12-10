
import unittest
from unittest.mock import MagicMock, patch
from types import SimpleNamespace

from dao.match_arena_service_impl import MatchArenaServiceImpl
from entity.matchmaking_strategy import RankedStrategy


class TestRatingUpdate(unittest.TestCase):

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_rating_recalculated_and_saved(self, mock_get_connection):
        connection = MagicMock()
        cursor = MagicMock()

        mock_get_connection.return_value = connection
        connection.cursor.return_value = cursor

        cursor.fetchone.side_effect = [
            SimpleNamespace(
                SkillRating=1000,
                Team=1,
                WinningTeam=1
            ),
            SimpleNamespace(SkillRating=1000)
        ]

        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        new_rating = service.update_rating(
            player_id=1,
            match_id=501
        )

        self.assertEqual(new_rating, 1016)

        player_update = [
            call for call in cursor.execute.call_args_list
            if "UPDATE Player" in call.args[0]
        ]

        leaderboard_update = [
            call for call in cursor.execute.call_args_list
            if "UPDATE LeaderboardEntry" in call.args[0]
        ]

        self.assertEqual(len(player_update), 1)
        self.assertEqual(len(leaderboard_update), 1)

        self.assertEqual(player_update[0].args[1], (1016, 1))
        self.assertEqual(
            leaderboard_update[0].args[1],
            (1016, 1)
        )

        connection.commit.assert_called_once()
        connection.rollback.assert_not_called()
        cursor.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
