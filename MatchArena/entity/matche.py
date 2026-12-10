from datetime import datetime


class Matche:

    def __init__(
        self,
        match_id=None,
        region=None,
        formed_at=None,
        status="InProgress"
    ):
        self.match_id = match_id
        self.region = region
        self.formed_at = formed_at if formed_at is not None else datetime.now()
        self.status = status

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
    def formed_at(self):
        return self._formed_at

    @formed_at.setter
    def formed_at(self, value):
        if not isinstance(value, datetime):
            raise ValueError("Formed at must be a datetime value.")
        self._formed_at = value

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