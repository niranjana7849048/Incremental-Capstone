
import unittest
from datetime import datetime, timedelta

from entity.matchmaking_queue import MatchmakingQueue
from entity.matchmaking_strategy import RankedStrategy
from main.in_memory_processing import InMemoryMatchProcessor
from main.skill_band_sweep import ScheduledSkillBandWideningSweep


class TestSkillBandWidening(unittest.TestCase):

    def test_long_waiting_player_gets_wider_skill_band(self):
        now = datetime.now()

        waiting_player = MatchmakingQueue(
            player_id=1,
            region="Chennai",
            skill_rating=1000,
            joined_at=now - timedelta(minutes=10)
        )

        new_player = MatchmakingQueue(
            player_id=2,
            region="Chennai",
            skill_rating=1200,
            joined_at=now
        )

        queue_entries = [waiting_player, new_player]
        skill_bands = {}

        sweep = ScheduledSkillBandWideningSweep(
            queue_entries=queue_entries,
            skill_bands=skill_bands,
            wait_threshold=timedelta(minutes=5),
            widening_amount=150
        )

        sweep.run_sweep()

        strategy = RankedStrategy(skill_band=50)

        compatible_players = strategy.form_match(
            queue_entries,
            target_skill_rating=1000,
            widening_allowances=skill_bands
        )

        self.assertEqual(skill_bands[1], 150)
        self.assertEqual(
            [entry.player_id for entry in compatible_players],
            [1, 2]
        )

    def test_processor_uses_widened_skill_band(self):
        skill_bands = {}

        strategy = RankedStrategy(skill_band=50)

        processor = InMemoryMatchProcessor(
            strategy=strategy,
            match_size=2,
            skill_bands=skill_bands
        )

        processor.process_queue_event({
            "player_id": 1,
            "region": "Chennai",
            "skill_rating": 1000
        })

        processor.queue_entries[0].joined_at = (
            datetime.now() - timedelta(minutes=10)
        )

        sweep = ScheduledSkillBandWideningSweep(
            queue_entries=processor.queue_entries,
            skill_bands=skill_bands,
            wait_threshold=timedelta(minutes=5),
            widening_amount=150
        )

        sweep.run_sweep()

        processor.process_queue_event({
            "player_id": 2,
            "region": "Chennai",
            "skill_rating": 1200
        })

        matches = processor.get_matches_snapshot()

        self.assertEqual(len(matches), 1)
        self.assertEqual(
            [player.player_id for player in matches[0]["players"]],
            [1, 2]
        )


if __name__ == "__main__":
    unittest.main()
