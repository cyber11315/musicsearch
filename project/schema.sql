DROP TABLE IF EXISTS ListeningHistory;
DROP TABLE IF EXISTS Songs;
DROP TABLE IF EXISTS Users;

CREATE TABLE Users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL
);

CREATE TABLE Songs (
    track_id VARCHAR(255) PRIMARY KEY,
    track_name VARCHAR(255) NOT NULL,
    artist_name VARCHAR(255) NOT NULL
);

CREATE TABLE ListeningHistory (
    history_id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES Users(user_id),
    track_id VARCHAR(255) REFERENCES Songs(track_id),
    listened_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);