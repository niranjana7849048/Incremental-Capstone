USE MatchArenaDB;
GO

-- Insert 200 players
DECLARE @i INT = 1;

WHILE @i <= 200
BEGIN
    INSERT INTO Player (Username, Region, SkillRating, Status)
    VALUES (
        CONCAT('Player', @i),
        CASE WHEN @i % 3 = 0 THEN 'Asia'
             WHEN @i % 3 = 1 THEN 'Europe'
             ELSE 'America' END,
        1000 + (@i % 500),
        CASE WHEN @i % 2 = 0 THEN 'Online' ELSE 'Offline' END
    );

    SET @i = @i + 1;
END;
GO

-- Insert 200 matchmaking queue entries
INSERT INTO MatchmakingQueue (PlayerID, Region, SkillRating, JoinedAt)
SELECT
    PlayerID,
    Region,
    SkillRating,
    DATEADD(SECOND, PlayerID, SYSDATETIME())
FROM Player;
GO

-- Insert 10 matches
DECLARE @j INT = 1;

WHILE @j <= 10
BEGIN
    INSERT INTO Matche (Region, FormedAt)
    VALUES (
        CASE WHEN @j % 3 = 0 THEN 'Asia'
             WHEN @j % 3 = 1 THEN 'Europe'
             ELSE 'America' END,
        SYSDATETIME()
    );

    SET @j = @j + 1;
END;
GO

-- Insert 20 match participants
INSERT INTO MatchParticipant (MatchID, PlayerID, Team)
SELECT
    ((PlayerID - 1) % 10) + 1,
    PlayerID,
    CASE WHEN PlayerID % 2 = 0 THEN 1 ELSE 2 END
FROM Player
WHERE PlayerID <= 20;
GO

-- Insert 10 match results
INSERT INTO MatchResult (MatchID, WinningTeam, RecordedAt)
SELECT
    MatchID,
    CASE WHEN MatchID % 2 = 0 THEN 1 ELSE 2 END,
    SYSDATETIME()
FROM Matche;
GO

-- Insert 200 leaderboard entries
INSERT INTO LeaderboardEntry (PlayerID, SkillRating, UpdatedAt)
SELECT
    PlayerID,
    SkillRating,
    SYSDATETIME()
FROM Player;
GO

PRINT 'Sample data inserted successfully.';
GO