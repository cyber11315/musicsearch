from fastapi import FastAPI, Query
from pydantic import BaseModel
import sqlite3

app = FastAPI()

# 建立簡單的資料庫連線輔助函數
def get_db_connection():
    conn = sqlite3.connect('music.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.get("/search/songs")
def search_songs(q: str = Query(..., min_length=1, description="輸入歌曲名稱或歌手關鍵字")):
    conn = get_db_connection()
    # 使用 LIKE 進行模糊搜尋
    query = "SELECT * FROM Songs WHERE LOWER(Title) LIKE LOWER(?) OR LOWER(ArtistName) LIKE LOWER(?) LIMIT 20"
    keyword = f"%{q}%"
    rows = conn.execute(query, (keyword, keyword)).fetchall()
    conn.close()
    return {"results": [dict(row) for row in rows]}

@app.get("/recommendations/users/{user_id}")
def get_recommendations(user_id: int):
    conn = get_db_connection()
    # 推薦邏輯：找出該使用者沒聽過的熱門歌曲
    query = """
        SELECT s.SongID, s.Title, s.ArtistName, SUM(l.PlayCount) as TotalPlays
        FROM Songs s
        JOIN ListeningHistory l ON s.SongID = l.SongID
        WHERE s.SongID NOT IN (SELECT SongID FROM ListeningHistory WHERE UserID = ?)
        GROUP BY s.SongID
        ORDER BY TotalPlays DESC
        LIMIT 10
    """
    rows = conn.execute(query, (user_id,)).fetchall()
    conn.close()
    return {"user_id": user_id, "recommendations": [dict(row) for row in rows]}