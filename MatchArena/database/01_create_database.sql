
IF DB_ID('MatchArenaDB') IS NULL
BEGIN
    CREATE DATABASE MatchArenaDB;
    PRINT 'MatchArenaDB created successfully.';
END
ELSE
BEGIN
    PRINT 'MatchArenaDB already exists.';
END;
GO
