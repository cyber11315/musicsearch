日期與進度

日期：2026-10-26

階段目標：完成 Chapter 4 音樂資料庫的第一版建置。

執行內容：解析 Million Song Dataset 與 Spotify 音樂資料表，並設計關聯式資料庫結構，以儲存歌曲元資料（Metadata）及使用者的歌曲聆聽紀錄。

遭遇問題與挑戰

問題一：外部資料整合。Million Song Dataset 的歌曲 ID 與 Spotify 的資料格式不同，需要一個統一的鍵值來串接兩邊的屬性。

問題二：資料量龐大。使用者聆聽紀錄（Listening History）屬於高頻繁寫入的資料，未建立索引查詢會非常緩慢。

解決方案與研究紀錄

針對問題一：在歌曲主表中以內部產生的 SongID 作為主鍵，並保留 MillionSongID 與 SpotifyURI 作為對外參照的唯一索引欄位，確保資料能順利關聯且不衝突。

針對問題二：在聆聽紀錄表的 UserID 與 SongID 上建立外來鍵約束與索引（Index），以優化日後針對特定使用者或熱門歌曲的查詢效能。