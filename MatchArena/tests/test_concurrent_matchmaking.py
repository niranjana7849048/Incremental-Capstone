
import unittest
import threading

from entity.matchmaking_strategy import RankedStrategy
from main.in_memory_processing import InMemoryMatchProcessor


class TestConcurrentMatchmaking(unittest.TestCase):

    def test_simultaneous_queue_processing_does_not_duplicate_players(self):
        processor = InMemoryMatchProcessor(
            strategy=RankedStrategy(skill_band=100),
            match_size=2
        )

        barrier = threading.Barrier(2)

        def process_events(events):
            barrier.wait()

            for event in events:
                processor.process_queue_event(event)

        events_one = [
            {
                "player_id": 1,
                "region": "Chennai",
                "skill_rating": 1000
            },
            {
                "player_id": 2,
                "region": "Chennai",
                "skill_rating": 1020
            }
        ]

        events_two = [
            {
                "player_id": 3,
                "region": "Chennai",
                "skill_rating": 1010
            },
            {
                "player_id": 4,
                "region": "Chennai",
                "skill_rating": 1030
            }
        ]

        thread_one = threading.Thread(
            target=process_events,
            args=(events_one,)
        )

        thread_two = threading.Thread(
            target=process_events,
            args=(events_two,)
        )

        thread_one.start()
        thread_two.start()

        thread_one.join()
        thread_two.join()

        matches = processor.get_matches_snapshot()

        matched_player_ids = [
            player.player_id
            for match in matches
            for player in match["players"]
        ]

        self.assertEqual(len(matched_player_ids), 4)
        self.assertEqual(len(set(matched_player_ids)), 4)
        self.assertEqual(len(matches), 2)

        for match in matches:
            self.assertEqual(len(match["players"]), 2)


if __name__ == "__main__":
    unittest.main()
