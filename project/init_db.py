import sqlite3

# 建立並連線到資料庫 (檔案不存在會自動建立)
connection = sqlite3.connect('music.db')

# 讀取剛剛寫好的 schema.sql
with open('schema.sql', 'r', encoding='utf-8') as f:
    schema = f.read()

# 執行 SQL 語法建立資料表
connection.executescript(schema)
connection.commit()
connection.close()

print("資料庫 music.db 與資料表建立完成！")