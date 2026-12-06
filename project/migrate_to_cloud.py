import os
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTION_NAME = "songs_features"

def migrate():
    # 1. 連線至 Render PostgreSQL 並建表
    print("正在連線至 Render PostgreSQL...")
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()
    
    with open("schema_pg.sql", "r", encoding="utf-8") as f:
        cur.execute(f.read())
    conn.commit()
    print("PostgreSQL 資料表建立完成！")

    # 2. 讀取並清洗資料集 (過濾空值)
    print("正在讀取與清洗資料集...")
    df = pd.read_csv("dataset.csv")
    
    # 將常見的 Spotify CSV 欄位名稱統一對應到資料庫欄位
    column_mapping = {
        "track_name": "title",
        "name": "title",
        "artists": "artist",
        "artist_name": "artist",
        "track_genre": "genre"
    }
    df = df.rename(columns=column_mapping)
    print("目前資料集欄位：", df.columns.tolist()) # 印出確認

    df = df.dropna(subset=["track_id", "title", "artist", "danceability", "energy", "valence", "tempo"])
    df = df.drop_duplicates(subset=["track_id"]).head(5000)
    # 3. 批次寫入歌曲至 PostgreSQL
    song_records = [
        (row["track_id"], row["title"], row["artist"], row.get("genre", "Unknown"),
         float(row["danceability"]), float(row["energy"]), float(row["valence"]), float(row["tempo"]))
        for _, row in df.iterrows()
    ]
    execute_values(
        cur,
        """
        INSERT INTO Songs (track_id, title, artist, genre, danceability, energy, valence, tempo)
        VALUES %s ON CONFLICT (track_id) DO NOTHING
        """,
        song_records
    )

    # 4. 建立測試使用者 (ID: 2) 與模擬聆聽紀錄
    cur.execute("INSERT INTO Users (user_id, username) VALUES (2, 'test_user_2') ON CONFLICT (user_id) DO NOTHING;")
    sample_tracks = df["track_id"].head(5).tolist()
    for tid in sample_tracks:
        cur.execute(
            "INSERT INTO ListeningHistory (user_id, track_id, play_count) VALUES (2, %s, 5);",
            (tid,)
        )
    conn.commit()
    print(f"已成功寫入 {len(song_records)} 筆歌曲與測試使用者資料至 PostgreSQL！")

    # 5. 連線至 Qdrant Cloud 並寫入向量
    print("正在連線至 Qdrant Cloud...")
    qdrant = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
    
    # 建立 4 維音訊特徵 Collection (danceability, energy, valence, tempo 正規化)
    qdrant.recreate_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=4, distance=Distance.COSINE),
    )

    points = []
    for idx, (_, row) in enumerate(df.iterrows()):
        # 將 tempo 簡單縮放至 0~1 區間避免權重失衡
        vector = [
            float(row["danceability"]),
            float(row["energy"]),
            float(row["valence"]),
            float(row["tempo"]) / 200.0
        ]
        points.append(
            PointStruct(
                id=idx + 1,
                vector=vector,
                payload={
                    "track_id": row["track_id"],
                    "title": row["title"],
                    "artist": row["artist"],
                    "genre": row.get("genre", "Unknown")
                }
            )
        )

    # 分批上傳至 Qdrant
    batch_size = 500
    for i in range(0, len(points), batch_size):
        qdrant.upsert(collection_name=COLLECTION_NAME, points=points[i:i+batch_size])
    
    print(f"已成功上傳 {len(points)} 筆向量至 Qdrant Cloud！")
    cur.close()
    conn.close()

if __name__ == "__main__":
    migrate()