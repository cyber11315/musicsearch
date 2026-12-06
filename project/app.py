import streamlit as st
import requests
import pandas as pd

API_BASE_URL = "https://musicsearch-pstw.onrender.com"

st.set_page_config(page_title="音樂推薦系統", layout="wide")
st.title("🎵 音樂搜尋與推薦系統")

tab1, tab2 = st.tabs(["歌曲搜尋", "為您推薦"])

with tab1:
    st.header("搜尋歌曲")
    search_query = st.text_input("輸入歌曲名稱或歌手：")
    if st.button("搜尋"):
        if search_query:
            with st.spinner("搜尋中..."):
                try:
                    response = requests.get(f"{API_BASE_URL}/search/songs", params={"q": search_query})
                    if response.status_code == 200:
                        results = response.json()
                        st.dataframe(pd.DataFrame(results), use_container_width=True)
                    elif response.status_code == 404:
                        st.warning("資料庫中找不到符合的歌曲。")
                    else:
                        st.error(f"API 請求失敗 (狀態碼: {response.status_code})。")
                except requests.exceptions.ConnectionError:
                    st.error("無法連線至後端伺服器，請確認 FastAPI 已啟動。")
        else:
            st.warning("請輸入搜尋關鍵字。")

with tab2:
    st.header("個人化推薦")
    
    # 新增：給教授或使用者的測試提示
    st.markdown("💡 **測試建議**：目前資料庫中已有聆聽紀錄的使用者 ID 為 **2**。您也可以手動輸入其他 ID 進行測試。")
    
    # 將預設值 (value) 改為 2，方便展示時直接點擊
    user_id = st.number_input("輸入使用者 ID：", min_value=1, value=2, step=1)
    
    if st.button("獲取推薦"):
        with st.spinner("計算推薦名單中..."):
            try:
                response = requests.get(f"{API_BASE_URL}/recommendations", params={"user_id": user_id})
                if response.status_code == 200:
                    recommendations = response.json()
                    st.dataframe(pd.DataFrame(recommendations), use_container_width=True)
                elif response.status_code == 404:
                    st.info("該使用者目前沒有推薦資料。")
                else:
                    st.error(f"API 請求失敗 (狀態碼: {response.status_code})。")
            except requests.exceptions.ConnectionError:
                st.error("無法連線至後端伺服器，請確認 FastAPI 已啟動。")