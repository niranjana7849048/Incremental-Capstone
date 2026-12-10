
import time
import msvcrt
from threading import Thread

from util.db_connection import DBConnection
from dao.match_arena_service_impl import MatchArenaServiceImpl
from main.simulated_queue_stream import run_simulation


class MainModule:

    def __init__(self):
        self.connection = DBConnection.get_connection()
        self.service = MatchArenaServiceImpl()
        self.pipeline_thread = None
        self.leaderboard_region = None
        self.refresh_interval = 5

    def start_simulated_pipeline(self):
        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                SELECT PlayerID
                FROM Player
                ORDER BY PlayerID
                """
            )
            player_ids = [row.PlayerID for row in cursor.fetchall()]

            cursor.execute(
                """
                SELECT DISTINCT Region
                FROM Player
                ORDER BY Region
                """
            )
            regions = [row.Region for row in cursor.fetchall()]

            cursor.execute(
                """
                SELECT MIN(SkillRating), MAX(SkillRating)
                FROM Player
                """
            )
            rating_range = cursor.fetchone()

            if not player_ids or not regions:
                print("No player data available to start the pipeline.")
                return

            self.pipeline_thread = Thread(
                target=run_simulation,
                args=(
                    player_ids,
                    regions,
                    1,
                    4,
                    200,
                    rating_range[0],
                    rating_range[1],
                    1,
                    3
                ),
                daemon=True
            )

            self.pipeline_thread.start()
            print("Simulated player pipeline started.")

        finally:
            cursor.close()

    def select_leaderboard_region(self):
        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                SELECT DISTINCT Region
                FROM Player
                ORDER BY Region
                """
            )
            regions = [row.Region for row in cursor.fetchall()]

            if not regions:
                print("No regions available.")
                return

            print("\nAvailable regions:")
            for region in regions:
                print(f"- {region}")

            selected_region = input(
                "Enter leaderboard region: "
            ).strip()

            if selected_region in regions:
                self.leaderboard_region = selected_region
            else:
                self.leaderboard_region = regions[0]
                print(
                    f"Invalid region. Using {self.leaderboard_region}."
                )

        finally:
            cursor.close()

    def display_queue_dashboard(self):
        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                SELECT
                    Region,
                    COUNT(*) AS QueueDepth,
                    AVG(
                        CAST(
                            DATEDIFF(
                                SECOND,
                                JoinedAt,
                                SYSDATETIME()
                            ) AS FLOAT
                        )
                    ) AS AverageWait
                FROM MatchmakingQueue
                WHERE Status = ?
                GROUP BY Region
                ORDER BY Region
                """,
                ("Waiting",)
            )

            rows = cursor.fetchall()

            print("\n--- Regional Queue Dashboard ---")

            if not rows:
                print("No players currently waiting.")

            for row in rows:
                print(
                    f"Region: {row.Region} | "
                    f"Queue depth: {row.QueueDepth} | "
                    f"Average wait: {row.AverageWait:.2f} seconds"
                )

        finally:
            cursor.close()

    def display_matches_per_minute(self):
        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                SELECT COUNT(*)
                FROM Matche
                WHERE FormedAt >= DATEADD(
                    MINUTE,
                    -1,
                    SYSDATETIME()
                )
                """
            )

            count = cursor.fetchone()[0]
            print(
                f"\nMatches formed in the last minute: {count}"
            )

        finally:
            cursor.close()

    def display_leaderboard(self):
        if not self.leaderboard_region:
            print("Leaderboard region is not selected.")
            return

        try:
            entries = self.service.get_leaderboard_snapshot(
                self.leaderboard_region,
                10
            )

            print(
                f"\n--- Top 10 Leaderboard: "
                f"{self.leaderboard_region} ---"
            )

            if not entries:
                print("No leaderboard entries found.")
                return

            for rank, entry in enumerate(entries, start=1):
                print(
                    f"{rank}. Player ID: {entry.PlayerID} | "
                    f"Username: {entry.Username} | "
                    f"Rating: {entry.SkillRating}"
                )

        except Exception as error:
            print(f"Unable to display leaderboard: {error}")

    def manage_player_ban(self):
        try:
            player_id = int(input("Enter player ID: "))
            duration = input("Enter ban duration: ").strip()
            reason = input("Enter ban reason: ").strip()

            result = self.service.ban_player(
                player_id,
                duration,
                reason
            )

            if result:
                print("Player banned successfully.")

        except ValueError as error:
            print(f"Invalid input: {error}")
        except Exception as error:
            print(f"Unable to ban player: {error}")

    def manage_player_unban(self):
        try:
            player_id = int(input("Enter player ID: "))

            result = self.service.unban_player(player_id)

            if result:
                print("Player unbanned successfully.")
            else:
                print("Player is not currently banned.")

        except ValueError as error:
            print(f"Invalid input: {error}")
        except Exception as error:
            print(f"Unable to unban player: {error}")

    def display_menu(self):
        print("\n--- MatchArena Menu ---")
        print("1. Refresh dashboard")
        print("2. Change leaderboard region")
        print("3. Ban player")
        print("4. Unban player")
        print("5. Exit")
        print(
            f"Press a menu number. "
            f"Dashboard refreshes every {self.refresh_interval} seconds."
        )

    def read_menu_choice(self):
        elapsed = 0

        while elapsed < self.refresh_interval:
            if msvcrt.kbhit():
                choice = msvcrt.getwch()

                if choice in "12345":
                    return choice

            time.sleep(0.1)
            elapsed += 0.1

        return None

    def refresh_dashboard(self):
        print("\n========== MatchArena Dashboard ==========")

        self.display_queue_dashboard()
        self.display_matches_per_minute()
        self.display_leaderboard()

        self.display_menu()

    def run(self):
        self.start_simulated_pipeline()
        self.select_leaderboard_region()

        try:
            while True:
                self.refresh_dashboard()

                choice = self.read_menu_choice()

                if choice == "1":
                    continue
                elif choice == "2":
                    self.select_leaderboard_region()
                elif choice == "3":
                    self.manage_player_ban()
                elif choice == "4":
                    self.manage_player_unban()
                elif choice == "5":
                    print("\nExiting MatchArena.")
                    break

        except KeyboardInterrupt:
            print("\nMatchArena stopped.")

        finally:
            self.connection.close()
            DBConnection.connection = None


if __name__ == "__main__":
    app = MainModule()
    app.run()
