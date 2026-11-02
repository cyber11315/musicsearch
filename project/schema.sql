-- 1. 建立使用者資料表
CREATE TABLE Users (
    UserID INT PRIMARY KEY,
    UserName VARCHAR(100) NOT NULL,
    RegistrationDate DATE
);

-- 2. 建立歌曲資料表 (整合 Million Song Dataset 與 Spotify 資料)
CREATE TABLE Songs (
    SongID INT PRIMARY KEY,
    MillionSongID VARCHAR(50) UNIQUE,
    SpotifyURI VARCHAR(50) UNIQUE,
    Title VARCHAR(255) NOT NULL,
    ArtistName VARCHAR(255) NOT NULL,
    DurationSeconds INT,
    ReleaseYear INT
);

-- 3. 建立使用者聆聽紀錄表 (處理 User Listening Records)
CREATE TABLE ListeningHistory (
    RecordID INT PRIMARY KEY,
    UserID INT,
    SongID INT,
    ListenTimestamp DATETIME NOT NULL,
    PlayCount INT DEFAULT 1,
    FOREIGN KEY (UserID) REFERENCES Users(UserID) ON DELETE CASCADE,
    FOREIGN KEY (SongID) REFERENCES Songs(SongID) ON DELETE CASCADE
);