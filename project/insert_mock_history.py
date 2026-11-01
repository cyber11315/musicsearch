import sqlite3

conn = sqlite3.connect('music.db')
cursor = conn.cursor()

# 新增測試使用者 (ID: 2)
cursor.execute("""
    INSERT OR IGNORE INTO Users (user_id, username, email) 
    VALUES (2, 'TestUser', 'test2@example.com')
""")

# 從資料庫抓取 5 首歌作為關聯基礎
cursor.execute("SELECT track_id FROM Songs LIMIT 5")
songs = cursor.fetchall()

if songs:
    # 將這 5 首歌寫入使用者 2 的聆聽紀錄
    for song in songs:
        track_id = song[0]
        cursor.execute("""
            INSERT INTO ListeningHistory (user_id, track_id) 
            VALUES (?, ?)
        """, (2, track_id))
    
    conn.commit()
    print("成功！已為使用者 ID: 2 建立推薦與聆聽紀錄。")
else:
    print("錯誤：Songs 資料表目前是空的，請先匯入歌曲資料。")

conn.close()