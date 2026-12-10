from datetime import datetime


class MatchResult:

    def __init__(
        self,
        result_id=None,
        match_id=None,
        winning_team=None,
        recorded_at=None
    ):
        self.result_id = result_id
        self.match_id = match_id
        self.winning_team = winning_team
        self.recorded_at = recorded_at if recorded_at is not None else datetime.now()

    @property
    def result_id(self):
        return self._result_id

    @result_id.setter
    def result_id(self, value):
        if value is not None and (
            not isinstance(value, int) or isinstance(value, bool) or value <= 0
        ):
            raise ValueError("Result ID must be a positive integer.")
        self._result_id = value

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
    def winning_team(self):
        return self._winning_team

    @winning_team.setter
    def winning_team(self, value):
        if value is not None and (
            not isinstance(value, int) or isinstance(value, bool) or value <= 0
        ):
            raise ValueError("Winning team must be a positive integer.")
        self._winning_team = value

    @property
    def recorded_at(self):
        return self._recorded_at

    @recorded_at.setter
    def recorded_at(self, value):
        if not isinstance(value, datetime):
            raise ValueError("Recorded at must be a datetime value.")
        self._recorded_at = value