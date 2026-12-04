-- MS SQL Server Schema for MovieRecommenderDB
-- Run manually if desired, or let backend/db/database.py initialize automatically on startup.

IF DB_ID(N'MovieRecommenderDB') IS NULL
BEGIN
    CREATE DATABASE [MovieRecommenderDB];
END
GO

USE [MovieRecommenderDB];
GO

IF OBJECT_ID(N'dbo.watchlist_movies', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.watchlist_movies (
        id INT IDENTITY(1,1) PRIMARY KEY,
        tmdb_id INT NULL,
        title NVARCHAR(255) NOT NULL,
        release_year INT NULL,
        poster_url NVARCHAR(1000) NULL,
        backdrop_url NVARCHAR(1000) NULL,
        overview NVARCHAR(MAX) NULL,
        genres NVARCHAR(500) NULL,
        runtime_minutes INT NULL,
        tmdb_rating DECIMAL(3, 1) NULL,
        llm_reason NVARCHAR(1000) NULL,
        mood_prompt NVARCHAR(500) NULL,
        is_watched BIT NOT NULL CONSTRAINT DF_watchlist_is_watched DEFAULT (0),
        user_rating TINYINT NULL CONSTRAINT CK_watchlist_user_rating CHECK (user_rating IS NULL OR (user_rating >= 1 AND user_rating <= 5)),
        user_notes NVARCHAR(1000) NULL,
        watched_at DATETIME2 NULL,
        created_at DATETIME2 NOT NULL CONSTRAINT DF_watchlist_created_at DEFAULT (SYSUTCDATETIME()),
        updated_at DATETIME2 NOT NULL CONSTRAINT DF_watchlist_updated_at DEFAULT (SYSUTCDATETIME())
    );
END
GO

IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE name = N'IX_watchlist_movies_tmdb_id'
      AND object_id = OBJECT_ID(N'dbo.watchlist_movies')
)
BEGIN
    CREATE UNIQUE INDEX IX_watchlist_movies_tmdb_id
        ON dbo.watchlist_movies (tmdb_id)
        WHERE tmdb_id IS NOT NULL;
END
GO

IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE name = N'IX_watchlist_movies_is_watched_created'
      AND object_id = OBJECT_ID(N'dbo.watchlist_movies')
)
BEGIN
    CREATE INDEX IX_watchlist_movies_is_watched_created
        ON dbo.watchlist_movies (is_watched, created_at DESC);
END
GO
