
class PlayerNotFoundError(Exception):
    def __init__(self, message="Player does not exist."):
        super().__init__(message)
