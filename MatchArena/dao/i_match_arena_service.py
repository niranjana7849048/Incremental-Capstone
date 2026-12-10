
from abc import ABC, abstractmethod


class IMatchArenaService(ABC):

    @abstractmethod
    def enqueue_player(self, player_id, region):
        pass

    @abstractmethod
    def dequeue_player(self, queue_entry_id):
        pass

    @abstractmethod
    def form_match(self, region):
        pass

    @abstractmethod
    def submit_match_result(self, match_id, winning_team):
        pass

    @abstractmethod
    def update_rating(self, player_id, match_id):
        pass

    @abstractmethod
    def get_leaderboard_snapshot(self, region, top_n):
        pass

    @abstractmethod
    def ban_player(self, player_id, duration, reason):
        pass

    @abstractmethod
    def unban_player(self, player_id):
        pass
