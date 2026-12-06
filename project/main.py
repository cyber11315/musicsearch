import os
import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, HTTPException
from qdrant_client import QdrantClient
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="音樂推薦系統雲端 API")

DATABASE_URL = os.getenv("DATABASE_URL")
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTION_NAME = "songs_features"

qdrant_client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)

def get_db_connection():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

@app.get("/")
def health_check():
    return {"status": "ok", "message": "FastAPI 雲端服務運作正常"}

@app.get("/search")
def search_songs(q: str, limit: int = 10):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT track_id, title, artist, genre FROM Songs WHERE title ILIKE %s OR artist ILIKE %s LIMIT %s;",
        (f"%{q}%", f"%{q}%", limit)
    )
    results = cur.fetchall()
    cur.close()
    conn.close()
    return {"results": results}

@app.get("/recommend/{user_id}")
def recommend_for_user(user_id: int, limit: int = 10):
    conn = get_db_connection()
    cur = conn.cursor()
    
    # 1. 從 PostgreSQL 取得使用者最常聽的歌曲特徵作為基準向量
    cur.execute("""
        SELECT s.track_id, s.danceability, s.energy, s.valence, s.tempo
        FROM ListeningHistory lh
        JOIN Songs s ON lh.track_id = s.track_id
        WHERE lh.user_id = %s
        ORDER BY lh.play_count DESC LIMIT 1;
    """, (user_id,))
    fav_song = cur.fetchone()
    cur.close()
    conn.close()

    if not fav_song:
        raise HTTPException(status_code=404, detail="找不到該使用者的聆聽紀錄")

    # 2. 組合查詢向量並向 Qdrant Cloud 檢索最相似的歌曲
    query_vector = [
        float(fav_song["danceability"]),
        float(fav_song["energy"]),
        float(fav_song["valence"]),
        float(fav_song["tempo"]) / 200.0
    ]
    
    search_result = qdrant_client.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_vector,
        limit=limit + 1  # 多抓一首以排除原本聽過的同一首歌
    )

    recommendations = []
    for hit in search_result:
        if hit.payload["track_id"] != fav_song["track_id"]:
            recommendations.append({
                "track_id": hit.payload["track_id"],
                "title": hit.payload["title"],
                "artist": hit.payload["artist"],
                "genre": hit.payload["genre"],
                "similarity_score": round(hit.score, 4)
            })

    return {"user_id": user_id, "recommendations": recommendations[:limit]}