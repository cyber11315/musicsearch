日期與進度 (v6)

日期：2026-12-06

階段目標：將 Chapter 8 完成的 MLflow 音樂分類模型匯入 BentoML Model Store，封裝為具備自動型別驗證的推論服務並打包為 Docker 容器部署。

執行內容：透過 `bentoml.mlflow.import_model` 將先前訓練並驗證簽章的 `saved_model` 匯入本機 BentoML 模型倉庫；接著撰寫 `service.py` 定義 `@bentoml.service` 推論服務與 `Pydantic` 輸入資料模型（`danceability`、`energy`、`valence`、`tempo`），並透過 `bentofile.yaml` 打包為標準化 Bento（`music_genre_service:j3nrp2prisp7gwtq`）與獨立 Docker 映像檔，於本機 3000 埠口啟動服務並驗證 `/predict` API。

遭遇問題與挑戰

問題一：Windows 系統環境變數（PATH）尚未包含 Python 的 `Scripts` 目錄，導致終端機無法直接辨識 `bentoml` 指令。

問題二：`bentoml containerize` 建置完成後，生成的 Docker 映像檔預設使用具體版本雜湊標籤（`j3nrp2prisp7gwtq`）而非 `latest`，導致直接以 `latest` 啟動容器時找不到本地映像檔。

解決方案與研究紀錄

針對問題一：於 PowerShell 中將對應 Python 版本的 `Scripts` 路徑加入當前工作階段的 `$env:Path`（或改用 `python -m bentoml` 呼叫），順利執行模型列表查詢、Bento 打包與映像檔建置。

針對問題二：透過 `docker images` 確認實際產出的完整映像檔標籤（`music_genre_service:j3nrp2prisp7gwtq`）後啟動容器，並以 `Invoke-RestMethod` 發送 JSON 測試請求至 `http://127.0.0.1:3000/predict`，成功取得 `afrobeat` 與 `ambient` 預測結果。