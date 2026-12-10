
from math import pow
from types import SimpleNamespace

from dao.i_match_arena_service import IMatchArenaService
from util.db_connection import DBConnection
from exception.player_not_found_error import PlayerNotFoundError
from exception.player_banned_error import PlayerBannedError


class MatchArenaServiceImpl(IMatchArenaService):

    connection = None

    def __init__(self, strategy=None):
        MatchArenaServiceImpl.connection = DBConnection.get_connection()
        self.strategy = strategy

    def enqueue_player(self, player_id, region):

        if (
            not isinstance(player_id, int)
            or isinstance(player_id, bool)
            or player_id <= 0
        ):
            raise ValueError("Player ID must be a positive integer.")

        if not isinstance(region, str) or not region.strip():
            raise ValueError("Region cannot be empty.")

        region = region.strip()

        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                SELECT PlayerID, SkillRating, Status
                FROM Player
                WHERE PlayerID = ?
                """,
                (player_id,)
            )

            player = cursor.fetchone()

            if player is None:
                raise PlayerNotFoundError(
                    f"Player with ID {player_id} does not exist."
                )

            if player.Status == "Banned":
                raise PlayerBannedError(
                    f"Player with ID {player_id} is banned."
                )

            cursor.execute(
                """
                INSERT INTO MatchmakingQueue
                (PlayerID, Region, SkillRating, JoinedAt, Status)
                VALUES (?, ?, ?, SYSDATETIME(), ?)
                """,
                (player_id, region, player.SkillRating, "Waiting")
            )

            queue_entry_id = cursor.execute(
                "SELECT SCOPE_IDENTITY()"
            ).fetchone()[0]

            self.connection.commit()
            return queue_entry_id

        except Exception:
            self.connection.rollback()
            raise

        finally:
            cursor.close()

    def dequeue_player(self, queue_entry_id):

        if (
            not isinstance(queue_entry_id, int)
            or isinstance(queue_entry_id, bool)
            or queue_entry_id <= 0
        ):
            raise ValueError("Queue entry ID must be a positive integer.")

        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                DELETE FROM MatchmakingQueue
                WHERE QueueEntryID = ? AND Status = ?
                """,
                (queue_entry_id, "Waiting")
            )

            self.connection.commit()
            return cursor.rowcount > 0

        except Exception:
            self.connection.rollback()
            raise

        finally:
            cursor.close()

    def form_match(self, region):

        if not isinstance(region, str) or not region.strip():
            raise ValueError("Region cannot be empty.")

        region = region.strip()

        if self.strategy is None:
            raise ValueError("A matchmaking strategy must be configured.")

        cursor = self.connection.cursor()

        try:
            cursor.execute("BEGIN TRANSACTION")

            cursor.execute(
                """
                SELECT
                    QueueEntryID,
                    PlayerID,
                    SkillRating
                FROM MatchmakingQueue WITH (UPDLOCK, HOLDLOCK)
                WHERE Region = ? AND Status = ?
                ORDER BY JoinedAt, QueueEntryID
                """,
                (region, "Waiting")
            )

            rows = cursor.fetchall()

            entries = [
                SimpleNamespace(
                    queue_entry_id=row.QueueEntryID,
                    player_id=row.PlayerID,
                    skill_rating=row.SkillRating
                )
                for row in rows
            ]

            if len(entries) < 2:
                self.connection.rollback()
                return None

            selected_pair = None

            for index, first in enumerate(entries[:-1]):

                compatible = self.strategy.form_match(
                    entries,
                    first.skill_rating
                )

                compatible_ids = {
                    entry.queue_entry_id for entry in compatible
                }

                second = next(
                    (
                        entry for entry in entries[index + 1:]
                        if entry.queue_entry_id in compatible_ids
                    ),
                    None
                )

                if second is not None:
                    selected_pair = (first, second)
                    break

            if selected_pair is None:
                self.connection.rollback()
                return None

            first, second = selected_pair

            cursor.execute(
                """
                INSERT INTO Matche (Region)
                OUTPUT INSERTED.MatchID
                VALUES (?)
                """,
                (region,)
            )

            match_id = cursor.fetchone()[0]

            cursor.execute(
                """
                INSERT INTO MatchParticipant (MatchID, PlayerID, Team)
                VALUES (?, ?, ?), (?, ?, ?)
                """,
                (
                    match_id, first.player_id, 1,
                    match_id, second.player_id, 2
                )
            )

            cursor.execute(
                """
                DELETE FROM MatchmakingQueue
                WHERE QueueEntryID IN (?, ?)
                """,
                (first.queue_entry_id, second.queue_entry_id)
            )

            self.connection.commit()
            return match_id

        except Exception:
            self.connection.rollback()
            raise

        finally:
            cursor.close()

    def submit_match_result(self, match_id, winning_team):

        if (
            not isinstance(match_id, int)
            or isinstance(match_id, bool)
            or match_id <= 0
        ):
            raise ValueError("Match ID must be a positive integer.")

        if winning_team not in (1, 2):
            raise ValueError("Winning team must be 1 or 2.")

        cursor = self.connection.cursor()

        try:
            cursor.execute(
                "SELECT MatchID FROM Matche WHERE MatchID = ?",
                (match_id,)
            )

            if cursor.fetchone() is None:
                raise ValueError(
                    f"Match with ID {match_id} does not exist."
                )

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM MatchParticipant
                WHERE MatchID = ? AND Team = ?
                """,
                (match_id, winning_team)
            )

            if cursor.fetchone()[0] == 0:
                raise ValueError(
                    "Winning team does not exist in this match."
                )

            cursor.execute(
                """
                INSERT INTO MatchResult
                (MatchID, WinningTeam, RecordedAt)
                VALUES (?, ?, SYSDATETIME())
                """,
                (match_id, winning_team)
            )

            cursor.execute(
                """
                UPDATE Matche
                SET Status = ?
                WHERE MatchID = ?
                """,
                ("Completed", match_id)
            )

            self.connection.commit()
            return True

        except Exception:
            self.connection.rollback()
            raise

        finally:
            cursor.close()

    def update_rating(self, player_id, match_id):

        if (
            not isinstance(player_id, int)
            or isinstance(player_id, bool)
            or player_id <= 0
        ):
            raise ValueError("Player ID must be a positive integer.")

        if (
            not isinstance(match_id, int)
            or isinstance(match_id, bool)
            or match_id <= 0
        ):
            raise ValueError("Match ID must be a positive integer.")

        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                SELECT
                    P.SkillRating,
                    MP.Team,
                    MR.WinningTeam
                FROM Player P
                JOIN MatchParticipant MP
                    ON P.PlayerID = MP.PlayerID
                JOIN MatchResult MR
                    ON MP.MatchID = MR.MatchID
                WHERE P.PlayerID = ? AND MP.MatchID = ?
                """,
                (player_id, match_id)
            )

            player = cursor.fetchone()

            if player is None:

                cursor.execute(
                    "SELECT PlayerID FROM Player WHERE PlayerID = ?",
                    (player_id,)
                )

                if cursor.fetchone() is None:
                    raise PlayerNotFoundError(
                        f"Player with ID {player_id} does not exist."
                    )

                raise ValueError(
                    "Player did not participate in this completed match."
                )

            cursor.execute(
                """
                SELECT P.SkillRating
                FROM MatchParticipant MP
                JOIN Player P
                    ON MP.PlayerID = P.PlayerID
                WHERE MP.MatchID = ?
                  AND MP.PlayerID <> ?
                """,
                (match_id, player_id)
            )

            opponent = cursor.fetchone()

            if opponent is None:
                raise ValueError("Opponent not found for this match.")

            current_rating = player.SkillRating
            opponent_rating = opponent.SkillRating

            actual_score = (
                1 if player.Team == player.WinningTeam else 0
            )

            expected_score = 1 / (
                1 + pow(10, (opponent_rating - current_rating) / 400)
            )

            k_factor = 32

            new_rating = round(
                current_rating
                + k_factor * (actual_score - expected_score)
            )

            cursor.execute(
                """
                UPDATE Player
                SET SkillRating = ?
                WHERE PlayerID = ?
                """,
                (new_rating, player_id)
            )

            cursor.execute(
                """
                UPDATE LeaderboardEntry
                SET SkillRating = ?, UpdatedAt = SYSDATETIME()
                WHERE PlayerID = ?
                """,
                (new_rating, player_id)
            )

            self.connection.commit()
            return new_rating

        except Exception:
            self.connection.rollback()
            raise

        finally:
            cursor.close()

    def get_leaderboard_snapshot(self, region, top_n):

        if not isinstance(region, str) or not region.strip():
            raise ValueError("Region cannot be empty.")

        if (
            not isinstance(top_n, int)
            or isinstance(top_n, bool)
            or top_n <= 0
        ):
            raise ValueError("Top N must be a positive integer.")

        region = region.strip()

        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                SELECT TOP (?)
                    P.PlayerID,
                    P.Username,
                    P.Region,
                    LE.SkillRating,
                    LE.UpdatedAt
                FROM LeaderboardEntry LE
                JOIN Player P
                    ON LE.PlayerID = P.PlayerID
                WHERE P.Region = ?
                ORDER BY LE.SkillRating DESC, P.PlayerID
                """,
                (top_n, region)
            )

            return cursor.fetchall()

        finally:
            cursor.close()

    def ban_player(self, player_id, duration, reason):

        if (
            not isinstance(player_id, int)
            or isinstance(player_id, bool)
            or player_id <= 0
        ):
            raise ValueError("Player ID must be a positive integer.")

        if not isinstance(duration, str) or not duration.strip():
            raise ValueError("Ban duration cannot be empty.")

        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("Ban reason cannot be empty.")

        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                UPDATE Player
                SET Status = ?
                WHERE PlayerID = ?
                """,
                ("Banned", player_id)
            )

            if cursor.rowcount == 0:
                raise PlayerNotFoundError(
                    f"Player with ID {player_id} does not exist."
                )

            self.connection.commit()
            return True

        except Exception:
            self.connection.rollback()
            raise

        finally:
            cursor.close()

    def unban_player(self, player_id):

        if (
            not isinstance(player_id, int)
            or isinstance(player_id, bool)
            or player_id <= 0
        ):
            raise ValueError("Player ID must be a positive integer.")

        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                UPDATE Player
                SET Status = ?
                WHERE PlayerID = ? AND Status = ?
                """,
                ("Offline", player_id, "Banned")
            )

            if cursor.rowcount == 0:

                cursor.execute(
                    "SELECT PlayerID FROM Player WHERE PlayerID = ?",
                    (player_id,)
                )

                if cursor.fetchone() is None:
                    raise PlayerNotFoundError(
                        f"Player with ID {player_id} does not exist."
                    )

                return False

            self.connection.commit()
            return True

        except Exception:
            self.connection.rollback()
            raise

        finally:
            cursor.close()
