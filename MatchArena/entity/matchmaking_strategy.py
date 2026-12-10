
from abc import ABC, abstractmethod


class MatchmakingStrategy(ABC):
    def __init__(self, skill_band):
        self.skill_band = skill_band

    @abstractmethod
    def form_match(self, queue_entries, target_skill_rating, widening_allowances=None):
        pass


class RankedStrategy(MatchmakingStrategy):
    def form_match(self, queue_entries, target_skill_rating, widening_allowances=None):
        widening_allowances = widening_allowances or {}

        target_allowance = max(
            (
                widening_allowances.get(entry.player_id, 0)
                for entry in queue_entries
                if entry.skill_rating == target_skill_rating
            ),
            default=0
        )

        allowed_band = self.skill_band + target_allowance

        return [
            entry
            for entry in queue_entries
            if abs(entry.skill_rating - target_skill_rating) <= allowed_band
        ]


class CasualStrategy(MatchmakingStrategy):
    def form_match(self, queue_entries, target_skill_rating, widening_allowances=None):
        widening_allowances = widening_allowances or {}

        target_allowance = max(
            (
                widening_allowances.get(entry.player_id, 0)
                for entry in queue_entries
                if entry.skill_rating == target_skill_rating
            ),
            default=0
        )

        allowed_band = self.skill_band + target_allowance

        return [
            entry
            for entry in queue_entries
            if abs(entry.skill_rating - target_skill_rating) <= allowed_band
        ]
