USE MatchArenaDB;
GO

-- 1. Verify row counts
SELECT 'Player' AS TableName, COUNT(*) AS TotalRows FROM Player
UNION ALL
SELECT 'MatchmakingQueue', COUNT(*) FROM MatchmakingQueue
UNION ALL
SELECT 'Matche', COUNT(*) FROM Matche
UNION ALL
SELECT 'MatchParticipant', COUNT(*) FROM MatchParticipant
UNION ALL
SELECT 'MatchResult', COUNT(*) FROM MatchResult
UNION ALL
SELECT 'LeaderboardEntry', COUNT(*) FROM LeaderboardEntry;
GO

-- 2. Verify primary keys and foreign keys
SELECT
    TABLE_NAME,
    CONSTRAINT_NAME,
    CONSTRAINT_TYPE
FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS
ORDER BY TABLE_NAME, CONSTRAINT_TYPE;
GO

-- 3. Verify default constraints
SELECT
    t.name AS TableName,
    c.name AS ColumnName,
    dc.name AS DefaultConstraint,
    dc.definition AS DefaultValue
FROM sys.default_constraints dc
JOIN sys.columns c
    ON dc.parent_object_id = c.object_id
    AND dc.parent_column_id = c.column_id
JOIN sys.tables t
    ON dc.parent_object_id = t.object_id
ORDER BY t.name;
GO

-- 4. Verify matchmaking queue index
SELECT
    name AS IndexName,
    OBJECT_NAME(object_id) AS TableName
FROM sys.indexes
WHERE object_id = OBJECT_ID('MatchmakingQueue')
AND name = 'IX_MatchmakingQueue_Region_Status';
GO

-- 5. Verify foreign key relationships
SELECT
    fk.name AS ForeignKeyName,
    OBJECT_NAME(fk.parent_object_id) AS ChildTable,
    OBJECT_NAME(fk.referenced_object_id) AS ParentTable
FROM sys.foreign_keys fk
ORDER BY ChildTable;
GO

PRINT 'Database verification completed.';
GO