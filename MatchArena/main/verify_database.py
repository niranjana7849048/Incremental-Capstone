
from util.db_connection import DBConnection


def inspect_matches():
    connection = None
    cursor = None

    try:
        connection = DBConnection.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT MatchID, Region, FormedAt, Status
            FROM Matche
            ORDER BY MatchID
        """)

        print("\nALL MATCH RECORDS")
        for row in cursor.fetchall():
            print(row)

        cursor.execute("""
            SELECT
                MatchID,
                PlayerID,
                Team
            FROM MatchParticipant
            ORDER BY MatchID, Team, PlayerID
        """)

        print("\nALL MATCH PARTICIPANTS")
        for row in cursor.fetchall():
            print(row)

        cursor.execute("""
            SELECT MatchID, COUNT(*) AS ResultCount
            FROM MatchResult
            GROUP BY MatchID
            ORDER BY MatchID
        """)

        print("\nRESULTS PER MATCH")
        for row in cursor.fetchall():
            print(row)

    except Exception as error:
        print(f"Inspection failed: {error}")

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
            DBConnection.connection = None


if __name__ == "__main__":
    inspect_matches()
