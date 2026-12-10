
class Player:

    def __init__(
        self,
        player_id=None,
        username=None,
        region=None,
        skill_rating=1000,
        status="Offline"
    ):
        self.player_id = player_id
        self.username = username
        self.region = region
        self.skill_rating = skill_rating
        self.status = status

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
    def username(self):
        return self._username

    @username.setter
    def username(self, value):
        if value is not None:
            if not isinstance(value, str) or not value.strip():
                raise ValueError("Username must be a non-empty string.")
            if len(value) > 50:
                raise ValueError("Username cannot exceed 50 characters.")
        self._username = value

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
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Status must be a non-empty string.")
        if len(value) > 20:
            raise ValueError("Status cannot exceed 20 characters.")
        self._status = value