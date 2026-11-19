USE MatchArenaDB;
GO

CREATE TABLE Player
(
    PlayerID INT IDENTITY(1,1) PRIMARY KEY,
    Username NVARCHAR(50) NOT NULL UNIQUE,
    Region NVARCHAR(20) NOT NULL,
    SkillRating INT NOT NULL DEFAULT 1000,
    Status NVARCHAR(20) NOT NULL DEFAULT 'Offline'
);
GO

CREATE TABLE Matche
(
    MatchID INT IDENTITY(1,1) PRIMARY KEY,
    Region NVARCHAR(20) NOT NULL,
    FormedAt DATETIME2(6) NOT NULL,
    Status NVARCHAR(20) NOT NULL DEFAULT 'InProgress'
);
GO

CREATE TABLE MatchmakingQueue
(
    QueueEntryID BIGINT IDENTITY(1,1) PRIMARY KEY,
    PlayerID INT NOT NULL,
    Region NVARCHAR(20) NOT NULL,
    SkillRating INT NOT NULL,
    JoinedAt DATETIME2(6) NOT NULL,
    Status NVARCHAR(20) NOT NULL DEFAULT 'Waiting',

    CONSTRAINT FK_MatchmakingQueue_Player
        FOREIGN KEY (PlayerID)
        REFERENCES Player(PlayerID)
);
GO

CREATE TABLE MatchParticipant
(
    ParticipantID INT IDENTITY(1,1) PRIMARY KEY,
    MatchID INT NOT NULL,
    PlayerID INT NOT NULL,
    Team INT NOT NULL,

    CONSTRAINT FK_MatchParticipant_Matche
        FOREIGN KEY (MatchID)
        REFERENCES Matche(MatchID),

    CONSTRAINT FK_MatchParticipant_Player
        FOREIGN KEY (PlayerID)
        REFERENCES Player(PlayerID)
);
GO

CREATE TABLE MatchResult
(
    ResultID INT IDENTITY(1,1) PRIMARY KEY,
    MatchID INT NOT NULL,
    WinningTeam INT NOT NULL,
    RecordedAt DATETIME2(6) NOT NULL,

    CONSTRAINT FK_MatchResult_Matche
        FOREIGN KEY (MatchID)
        REFERENCES Matche(MatchID)
);
GO

CREATE TABLE LeaderboardEntry
(
    EntryID INT IDENTITY(1,1) PRIMARY KEY,
    PlayerID INT NOT NULL,
    SkillRating INT NOT NULL,
    UpdatedAt DATETIME2(6) NOT NULL,

    CONSTRAINT FK_LeaderboardEntry_Player
        FOREIGN KEY (PlayerID)
        REFERENCES Player(PlayerID)
);
GO

CREATE INDEX IX_MatchmakingQueue_Region_Status
ON MatchmakingQueue(Region, Status);
GO

PRINT 'All six MatchArena tables created successfully.';
GO
