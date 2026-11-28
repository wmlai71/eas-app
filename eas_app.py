import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="恒指 EAS", page_icon="📈")
st.title("恒指 EAS 計算")

keep_times = []
for h in range(9, 13):
    for m in range(0, 60, 5):
        t = f"{h:02d}:{m:02d}"
        if "09:35" <= t <= "12:00":
            keep_times.append(t)
for h in range(13, 16):
    for m in range(0, 60, 5):
        t = f"{h:02d}:{m:02d}"
        if "13:05" <= t <= "15:55":
            keep_times.append(t)

if st.button("計 EAS", use_container_width=True):
    with st.spinner("攞緊數據..."):
        df = yf.download("^HSI", period="1d", interval="5m", progress=False, auto_adjust=True)
        df_daily = yf.download("^HSI", period="1d", interval="1d", progress=False, auto_adjust=True)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        if isinstance(df_daily.columns, pd.MultiIndex):
            df_daily.columns = df_daily.columns.get_level_values(0)

        df.index = df.index.tz_convert("Asia/Hong_Kong")
        today = df[df.index.date == datetime.now().date()]
        today = today[today.index.strftime("%H:%M").isin(keep_times)]
        prices = today["Close"].dropna()

        close_1610 = float(df_daily["Close"].iloc[-1])
        idx_1610 = pd.Timestamp(datetime.now().date().strftime("%Y-%m-%d") + " 16:10:00").tz_localize("Asia/Hong_Kong")
        prices.loc[idx_1610] = close_1610
        prices = prices.sort_index()

        avg = prices.mean()
        st.metric(f"EAS ({len(prices)}/66)", f"{avg:.2f}")
        st.write(f"最高: {prices.max():.2f}  最低: {prices.min():.2f}  16:10: {close_1610:.2f}")
        st.dataframe(prices, use_container_width=True)