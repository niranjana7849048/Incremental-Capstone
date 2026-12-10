
from datetime import datetime


class MatchmakingQueue:

    def __init__(
        self,
        queue_entry_id=None,
        player_id=None,
        region=None,
        skill_rating=1000,
        joined_at=None,
        status="Waiting"
    ):
        self.queue_entry_id = queue_entry_id
        self.player_id = player_id
        self.region = region
        self.skill_rating = skill_rating
        self.joined_at = joined_at if joined_at is not None else datetime.now()
        self.status = status

    @property
    def queue_entry_id(self):
        return self._queue_entry_id

    @queue_entry_id.setter
    def queue_entry_id(self, value):
        if value is not None and (
            not isinstance(value, int) or isinstance(value, bool) or value <= 0
        ):
            raise ValueError("Queue entry ID must be a positive integer.")
        self._queue_entry_id = value

    @property
    def player_id(self):
        return self._player_id

    @player_id.setter
    def player_id(self, value):
        if value is not None and (
            not isinstance(value, int) or isinstance(value, bool) or value <= 0
        ):
            raise ValueError("Player ID must be a positive integer.")
        self._player_id = value

    @property
    def region(self):
        return self._region

    @region.setter
    def region(self, value):
        if value is not None:
            if not isinstance(value, str) or not value.strip():
                raise ValueError("Region must be a non-empty string.")
            if len(value) > 20:
                raise ValueError("Region cannot exceed 20 characters.")
        self._region = value

    @property
    def skill_rating(self):
        return self._skill_rating

    @skill_rating.setter
    def skill_rating(self, value):
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError("Skill rating must be an integer.")
        self._skill_rating = value

    @property
    def joined_at(self):
        return self._joined_at

    @joined_at.setter
    def joined_at(self, value):
        if not isinstance(value, datetime):
            raise ValueError("Joined at must be a datetime value.")
        self._joined_at = value

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Status must be a non-empty string.")
        if len(value) > 20:
            raise ValueError("Status cannot exceed 20 characters.")
        self._status = value
