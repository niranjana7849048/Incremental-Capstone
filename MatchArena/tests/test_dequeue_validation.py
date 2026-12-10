
import unittest
from unittest.mock import MagicMock, patch

from dao.match_arena_service_impl import MatchArenaServiceImpl
from entity.matchmaking_strategy import RankedStrategy


class TestDequeueValidation(unittest.TestCase):

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def setUp(self, mock_get_connection):
        self.connection = MagicMock()
        self.cursor = MagicMock()

        mock_get_connection.return_value = self.connection
        self.connection.cursor.return_value = self.cursor

        self.service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

    def test_invalid_queue_entry_ids(self):
        invalid_ids = [0, -1, True, 1.5, "10", None]

        for queue_entry_id in invalid_ids:
            with self.subTest(queue_entry_id=queue_entry_id):
                with self.assertRaisesRegex(
                    ValueError,
                    "Queue entry ID must be a positive integer."
                ):
                    self.service.dequeue_player(queue_entry_id)

        self.cursor.execute.assert_not_called()

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_valid_queue_entry_is_deleted(self, mock_get_connection):
        connection = MagicMock()
        cursor = MagicMock()

        mock_get_connection.return_value = connection
        connection.cursor.return_value = cursor
        cursor.rowcount = 1

        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        result = service.dequeue_player(101)

        self.assertTrue(result)
        cursor.execute.assert_called_once()
        self.assertEqual(cursor.execute.call_args.args[1], (101, "Waiting"))
        connection.commit.assert_called_once()
        cursor.close.assert_called_once()

    @patch("dao.match_arena_service_impl.DBConnection.get_connection")
    def test_nonexistent_queue_entry_returns_false(self, mock_get_connection):
        connection = MagicMock()
        cursor = MagicMock()

        mock_get_connection.return_value = connection
        connection.cursor.return_value = cursor
        cursor.rowcount = 0

        service = MatchArenaServiceImpl(
            strategy=RankedStrategy(skill_band=100)
        )

        result = service.dequeue_player(9999)

        self.assertFalse(result)
        connection.commit.assert_called_once()
        cursor.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
