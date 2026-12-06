日期與進度 (v4)

日期：2026-12-06

階段目標：使用 Render 平台部署 PostgreSQL 資料庫與 FastAPI 後端服務，並設定 Qdrant Cloud 向量資料庫服務。

執行內容：將原本本機端的 SQLite 單機架構升級為雲端分散式架構。在 Render 建立 PostgreSQL 資料庫實例，將原有資料表結構轉換為 PostgreSQL 相容語法（schema_pg.sql），並於 Qdrant Cloud 建立向量叢集儲存歌曲音訊特徵向量，透過資料遷移腳本（migrate_to_cloud.py）同步寫入雙資料庫；同時更新 FastAPI 後端程式碼與 requirements.txt，完成雲端 Web Service 部署與環境變數設定。

遭遇問題與挑戰

問題一：部署 FastAPI 至 Render 時，建置階段（Build）因找不到 requirements.txt 檔案而中斷並報錯（Exited with status 1）。

問題二：本機端 SQLite 與雲端 PostgreSQL 語法存在差異，且同時串接雲端關聯式資料庫與向量資料庫時，需確保資料庫連線字串與 API 金鑰不會在版本控制過程中外洩。

解決方案與研究紀錄

針對問題一：排查 GitHub 儲存庫結構後，確認程式碼與套件清單皆位於 project 子資料夾內，於 Render 服務設定中將 Root Directory 調整為 project，使建置指令能正確讀取相依套件並順利啟動服務。

針對問題二：調整主鍵自動遞增語法為 SERIAL PRIMARY KEY 以適配 PostgreSQL；金鑰管理方面，本機端使用 .env 搭配 .gitignore 隔離敏感資訊，雲端則於 Render 後台獨立配置 DATABASE_URL（採用內網連線 Internal Database URL）、QDRANT_URL 與 QDRANT_API_KEY。

補充紀錄：在部署前同步進行了 Git 歷史紀錄整理，透過建立新的根節點並結合 cherry-pick 指令，保留核心開發歷程並移除早期測試產生的冗餘 commit，使儲存庫版本紀錄維持整潔。