import sqlite3
import pandas as pd

print("正在讀取資料...")
df = pd.read_csv('dataset.csv')

# 【新增】：移除歌名或歌手為空值的無效資料，避免違反 NOT NULL 限制
df = df.dropna(subset=['track_name', 'artists'])

# 過濾掉重複的 track_id
df = df.drop_duplicates(subset=['track_id'])

# 欄位對應
df = df.rename(columns={
    'track_name': 'title',      
    'artists': 'artist',        
    'album_name': 'album'       
})

columns_to_keep = ['track_id', 'title', 'artist', 'album', 'popularity', 'duration_ms', 'track_genre']
df_final = df[columns_to_keep]

print("正在匯入完整資料至資料庫，請耐心等候...")
conn = sqlite3.connect('music.db')

# 確保寫入前清空舊資料避免重複
conn.execute("DELETE FROM Songs")
conn.commit()

# 將乾淨的資料寫入
df_final.to_sql('Songs', conn, if_exists='append', index=False)

conn.close()
print("成功！已清除無效與重複資料，並匯入完整資料集至 music.db")