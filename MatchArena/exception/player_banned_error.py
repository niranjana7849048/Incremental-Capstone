
class PlayerBannedError(Exception):
    def __init__(self, message="Player is currently banned from matchmaking."):
        super().__init__(message)
