import os
from fastapi import FastAPI, HTTPException
import psycopg2
from psycopg2.extras import RealDictCursor
from qdrant_client import QdrantClient
from dotenv import load_dotenv

# 載入 .env 環境變數
load_dotenv()

app = FastAPI()

# 讀取雲端資料庫憑證
DATABASE_URL = os.getenv("DATABASE_URL")
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

# 初始化 Qdrant 向量資料庫連線
qdrant = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)

def get_db_connection():
    """建立 PostgreSQL 連線並回傳 Dict 格式的游標"""
    conn = psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
    return conn

@app.get("/search")
def search_songs(keyword: str):
    """PostgreSQL 關聯式查詢：使用 ILIKE 進行不區分大小寫的模糊搜尋"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    # PostgreSQL 使用 %s 作為參數佔位符 (而非 SQLite 的 ?)
    cur.execute(
        "SELECT * FROM Songs WHERE track_name ILIKE %s OR artist_name ILIKE %s LIMIT 20",
        (f"%{keyword}%", f"%{keyword}%")
    )
    songs = cur.fetchall()
    
    cur.close()
    conn.close()
    
    if not songs:
        raise HTTPException(status_code=404, detail="找不到相關歌曲")
    return songs

@app.get("/recommendations/{user_id}")
def get_recommendations(user_id: int):
    """結合 PostgreSQL 與 Qdrant 的推薦邏輯"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    # 1. 從 PostgreSQL 撈取使用者的聆聽紀錄
    cur.execute("SELECT track_id FROM ListeningHistory WHERE user_id = %s", (user_id,))
    history = cur.fetchall()
    
    cur.close()
    conn.close()

    if not history:
        raise HTTPException(status_code=404, detail="無聆聽紀錄，無法產生推薦")

    # 取得使用者最近聽過的一首歌 ID 作為推薦基準
    recent_track_id = history[-1]['track_id']

    try:
        # 2. 透過 Qdrant 進行向量相似度搜尋 (這裡假設 Collection 名稱為 'songs')
        search_result = qdrant.recommend(
            collection_name="songs",
            positive=[recent_track_id],
            limit=5
        )
        
        # 整理 Qdrant 回傳的 payload
        recommendations = [
            {
                "track_id": hit.id,
                "track_name": hit.payload.get("track_name"),
                "artist_name": hit.payload.get("artist_name"),
                "score": hit.score
            }
            for hit in search_result
        ]
        return {"user_id": user_id, "recommendations": recommendations}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"向量推薦引擎發生錯誤: {str(e)}")