from fastapi import FastAPI, HTTPException
import sqlite3

app = FastAPI(title="Music Database API")

def get_db_connection():
    conn = sqlite3.connect('music.db')
    # 讓回傳的資料以字典 (dict) 形式呈現，方便轉為 JSON
    conn.row_factory = sqlite3.Row
    return conn

@app.get("/search/songs")
def search_songs(q: str):
    conn = get_db_connection()
    # 使用新欄位名稱 title 與 artist 進行模糊搜尋
    query = "SELECT * FROM Songs WHERE title LIKE ? OR artist LIKE ? LIMIT 50"
    keyword = f"%{q}%"
    rows = conn.execute(query, (keyword, keyword)).fetchall()
    conn.close()
    
    if not rows:
        raise HTTPException(status_code=404, detail="找不到符合的歌曲。")
    
    return [dict(row) for row in rows]

@app.get("/recommendations")
def get_recommendations(user_id: int):
    conn = get_db_connection()
    # 根據聆聽紀錄 (ListeningHistory) 關聯推薦歌曲
    query = """
        SELECT s.track_id, s.title, s.artist, s.album 
        FROM Songs s
        JOIN ListeningHistory h ON s.track_id = h.track_id
        WHERE h.user_id = ?
        ORDER BY h.listened_at DESC
        LIMIT 10
    """
    rows = conn.execute(query, (user_id,)).fetchall()
    conn.close()
    
    if not rows:
        raise HTTPException(status_code=404, detail="目前沒有推薦資料。")
        
    return [dict(row) for row in rows]