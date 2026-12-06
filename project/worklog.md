日期與進度 (v5)

日期：2026-12-06

階段目標：使用 MLflow Tracking 與 MLflow Signature 建立音樂分類模型，並透過 Docker 容器化部署模型推論服務。

執行內容：運用 Scikit-learn 的隨機森林演算法（RandomForestClassifier）搭配音訊特徵（danceability、energy、valence、tempo）訓練曲風分類模型。整合 MLflow Tracking 自動記錄超參數與模型評估指標（Accuracy、F1-score），並透過 infer_signature 鎖定輸入與輸出資料結構；最後撰寫 Dockerfile 將模型產物打包為獨立映像檔，於本機啟動容器提供 `/invocations` 預測 API。

遭遇問題與挑戰

問題一：Windows 本機環境尚未啟用虛擬機器平台（Virtual Machine Platform）與 WSL 2 元件，導致 Docker Desktop 安裝失敗且終端機無法辨識 docker 指令。

問題二：在 PowerShell 測試容器的 `/invocations` 預測端點時，多行雜湊表語法因換行解析問題導致 JSON 請求格式錯誤。

解決方案與研究紀錄

針對問題一：以系統管理員身分執行 `wsl --install` 啟用 Linux 子系統與虛擬化平台，重新開機並完成 Docker Desktop 安裝與引擎啟動後，順利建置映像檔並運行容器。

針對問題二：改用單行標準 JSON 字串搭配 `Invoke-RestMethod` 發送 POST 請求，成功通過 MLflow Signature 格式驗證並取得 `{afrobeat, ambient}` 曲風預測結果。

補充紀錄：為避免大型模型二進位檔與實驗紀錄佔用版本控制空間，於 `.gitignore` 新增排除 `mlruns/` 與 `saved_model/` 目錄。