import streamlit as st
import requests
import pandas as pd
import html
from bs4 import BeautifulSoup
from datetime import date
from io import BytesIO

# ------------------------
# パスワード設定
# ------------------------
PASSWORD = st.secrets["password"] 

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

# ------------------------
# ログイン画面
# ------------------------
if not st.session_state.authenticated:

    st.title("ログイン")

    password_input = st.text_input("パスワードを入力してください", type="password")

    if st.button("ログイン"):
        if password_input == PASSWORD:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("パスワードが違います")

# ------------------------
# ログイン後の画面
# ------------------------
else:

    st.title("Web記事取得ツール")

    st.write("年月を指定して Web の記事一覧を Excel で取得できます")

    # 年月入力
    col1, col2 = st.columns(2)

    with col1:
        year = st.number_input("年", min_value=2000, max_value=2100, value=2026)

    with col2:
        month = st.number_input("月", min_value=1, max_value=12, value=1)

    # ボタン
    if st.button("記事を取得"):

        st.write("取得中です...")

        # 月の開始日と終了日を作る
        start_date = date(int(year), int(month), 1)

        if month == 12:
            end_date = date(int(year)+1, 1, 1)
        else:
            end_date = date(int(year), int(month)+1, 1)

        url = "https://www.brookings.edu/wp-json/wp/v2/article"

        page = 1
        all_posts = []

        while True:
            params = {
                "after": start_date.isoformat()+"T00:00:00",
                "before": end_date.isoformat()+"T00:00:00",
                "per_page": 100,
                "page": page
            }

            r = requests.get(url, params=params)

            if r.status_code == 400:
                break
            
            if r.status_code != 200:
                st.error(f"APIエラー: {r.status_code}")
                break

            data = r.json()

            if not data:
                break

            all_posts.extend(data)
            page += 1

        if len(all_posts) > 0:
            st.success(f"{len(all_posts)}件の記事を取得しました")
        else:
            st.error("記事がありませんでした")

        # Excel作成
        rows = []

        for post in all_posts:
            title = BeautifulSoup(
                html.unescape(post["title"]["rendered"]),
                "lxml"
            ).get_text()

            date_str = post["date"][:10]
            link = post["link"]

            rows.append(["", date_str, title, link])

        df = pd.DataFrame(rows, columns=["#", "日付", "レポートタイトル", "URL"])

        output = BytesIO()
        df.to_excel(output, index=False, engine="openpyxl")
        excel_data = output.getvalue()

        st.download_button(
            label="Excelダウンロード",
            data=excel_data,
            file_name=f"brookings_{year}_{month}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )