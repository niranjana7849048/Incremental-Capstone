class MatchParticipant:

    def __init__(
        self,
        participant_id=None,
        match_id=None,
        player_id=None,
        team=None
    ):
        self.participant_id = participant_id
        self.match_id = match_id
        self.player_id = player_id
        self.team = team

    @property
    def participant_id(self):
        return self._participant_id

    @participant_id.setter
    def participant_id(self, value):
        if value is not None and (
            not isinstance(value, int) or isinstance(value, bool) or value <= 0
        ):
            raise ValueError("Participant ID must be a positive integer.")
        self._participant_id = value

    @property
    def match_id(self):
        return self._match_id

    @match_id.setter
    def match_id(self, value):
        if value is not None and (
            not isinstance(value, int) or isinstance(value, bool) or value <= 0
        ):
            raise ValueError("Match ID must be a positive integer.")
        self._match_id = value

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
    def team(self):
        return self._team

    @team.setter
    def team(self, value):
        if value is not None and (
            not isinstance(value, int) or isinstance(value, bool) or value <= 0
        ):
            raise ValueError("Team must be a positive integer.")
        self._team = value