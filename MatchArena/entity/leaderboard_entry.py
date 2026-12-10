from datetime import datetime


class LeaderboardEntry:

    def __init__(
        self,
        entry_id=None,
        player_id=None,
        skill_rating=1000,
        updated_at=None
    ):
        self.entry_id = entry_id
        self.player_id = player_id
        self.skill_rating = skill_rating
        self.updated_at = updated_at if updated_at is not None else datetime.now()

    @property
    def entry_id(self):
        return self._entry_id

    @entry_id.setter
    def entry_id(self, value):
        if value is not None and (
            not isinstance(value, int) or isinstance(value, bool) or value <= 0
        ):
            raise ValueError("Entry ID must be a positive integer.")
        self._entry_id = value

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
    def skill_rating(self):
        return self._skill_rating

    @skill_rating.setter
    def skill_rating(self, value):
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError("Skill rating must be an integer.")
        self._skill_rating = value

    @property
    def updated_at(self):
        return self._updated_at

    @updated_at.setter
    def updated_at(self, value):
        if not isinstance(value, datetime):
            raise ValueError("Updated at must be a datetime value.")
        self._updated_at = value