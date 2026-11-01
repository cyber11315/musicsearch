CREATE TABLE Users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    email TEXT UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. 歌曲資料表 (Songs) - 對應 dataset.csv 的特徵
CREATE TABLE Songs (
    track_id TEXT PRIMARY KEY,       -- 對應 dataset.csv 的 track_id (Spotify ID)
    title TEXT NOT NULL,             -- 對應 dataset.csv 的 track_name
    artist TEXT NOT NULL,            -- 對應 dataset.csv 的 artists
    album TEXT,                      -- 對應 dataset.csv 的 album_name
    popularity INTEGER,              -- 對應 dataset.csv 的 popularity
    duration_ms INTEGER,             -- 對應 dataset.csv 的 duration_ms
    track_genre TEXT                 -- 對應 dataset.csv 的 track_genre
);

-- 3. 聆聽紀錄資料表 (ListeningHistory) - 關聯使用者與歌曲
CREATE TABLE ListeningHistory (
    history_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    track_id TEXT NOT NULL,
    listened_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (track_id) REFERENCES Songs(track_id) ON DELETE CASCADE
);