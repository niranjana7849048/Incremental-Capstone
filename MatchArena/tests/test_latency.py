
import unittest
from concurrent.futures import ThreadPoolExecutor

from entity.matchmaking_strategy import RankedStrategy
from main.in_memory_processing import InMemoryMatchProcessor


class TestMatchmakingLatency(unittest.TestCase):

    def test_2000_players_across_5_regions_are_matched_within_15_seconds(self):
        processor = InMemoryMatchProcessor(
            strategy=RankedStrategy(skill_band=100),
            match_size=2
        )

        regions = [
            "Chennai",
            "Bangalore",
            "Hyderabad",
            "Mumbai",
            "Delhi"
        ]

        events = [
            {
                "player_id": player_id,
                "region": regions[(player_id - 1) % 5],
                "skill_rating": 1000
            }
            for player_id in range(1, 2001)
        ]

        with ThreadPoolExecutor(max_workers=50) as executor:
            list(executor.map(processor.process_queue_event, events))

        matches = processor.get_matches_snapshot()

        latencies = [
            (match["formed_at"] - player.joined_at).total_seconds()
            for match in matches
            for player in match["players"]
        ]

        matched_player_ids = [
            player.player_id
            for match in matches
            for player in match["players"]
        ]

        self.assertEqual(len(matches), 1000)
        self.assertEqual(len(matched_player_ids), 2000)
        self.assertEqual(len(set(matched_player_ids)), 2000)
        self.assertEqual(len(latencies), 2000)
        self.assertLess(max(latencies), 15)

        print(f"Players processed: 2000")
        print(f"Regions: 5")
        print(f"Matches formed: {len(matches)}")
        print(f"Maximum player wait time: {max(latencies):.6f} seconds")


if __name__ == "__main__":
    unittest.main()
