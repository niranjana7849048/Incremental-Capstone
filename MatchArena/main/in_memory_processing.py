
from datetime import datetime
from threading import Lock
from entity.matchmaking_queue import MatchmakingQueue


class InMemoryMatchProcessor:
    def __init__(self, strategy, match_size, skill_bands=None):
        if not isinstance(match_size, int) or isinstance(match_size, bool) or match_size <= 0:
            raise ValueError("Match size must be a positive integer.")

        self.strategy = strategy
        self.match_size = match_size
        self.skill_bands = skill_bands if skill_bands is not None else {}
        self.queue_entries = []
        self.formed_matches = []
        self.lock = Lock()

    def process_queue_event(self, event):
        with self.lock:
            entry = MatchmakingQueue(
                player_id=event["player_id"],
                region=event["region"],
                skill_rating=event["skill_rating"],
                joined_at=datetime.now()
            )

            self.queue_entries.append(entry)
            self._form_matches(entry.region)

    def _form_matches(self, region):
        regional_entries = [
            entry for entry in self.queue_entries
            if entry.region == region
        ]

        while regional_entries:
            target_rating = regional_entries[0].skill_rating

            compatible_players = self.strategy.form_match(
                regional_entries,
                target_rating,
                self.skill_bands
            )

            if len(compatible_players) < self.match_size:
                break

            matched_players = compatible_players[:self.match_size]

            match = {
                "match_id": len(self.formed_matches) + 1,
                "region": region,
                "players": matched_players,
                "formed_at": datetime.now()
            }

            self.formed_matches.append(match)

            matched_ids = {id(player) for player in matched_players}

            self.queue_entries[:] = [
                entry for entry in self.queue_entries
                if id(entry) not in matched_ids
         ]

            regional_entries = [
                entry for entry in self.queue_entries
                if entry.region == region
            ]

    def get_queue_snapshot(self):
        with self.lock:
            return list(self.queue_entries)

    def get_matches_snapshot(self):
        with self.lock:
            return list(self.formed_matches)
