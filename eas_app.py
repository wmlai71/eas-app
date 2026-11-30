import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime, date

st.set_page_config(page_title="恒指 EAS", page_icon="📈")
st.title("恒指 EAS 計算")

# 俾你揀日期，預設今日，但可以揀返 27/11
target_date = st.date_input("揀返要計嗰日", value=date.today())

keep_times = []
import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime, date

st.set_page_config(page_title="恒指 EAS", page_icon="📈")
st.title("恒指 EAS 計算")

# 俾你揀日期，預設今日，但可以揀返 27/11
target_date = st.date_input("揀返要計嗰日", value=date.today())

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
        # 要攞多幾日，先搵到 27/11 嗰日
        df = yf.download("^HSI", period="5d", interval="5m", progress=False, auto_adjust=True)
        df_daily = yf.download("^HSI", period="5d", interval="1d", progress=False, auto_adjust=True)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        if isinstance(df_daily.columns, pd.MultiIndex):
            df_daily.columns = df_daily.columns.get_level_values(0)

        df.index = df.index.tz_convert("Asia/Hong_Kong")
        df_daily.index = df_daily.index.tz_convert("Asia/Hong_Kong")

        # Yahoo 標籤係開市時間，要 +5分鐘先等於嗰一刻嘅價
        df.index = df.index + pd.Timedelta(minutes=5)

        today = df[df.index.date == target_date]
        today = today[today.index.strftime("%H:%M").isin(keep_times)]
        prices = today["Close"].dropna()

        # 搵返嗰日嘅收市價做 16:10
        daily_row = df_daily[df_daily.index.date == target_date]
        if len(daily_row) == 0:
            st.error(f"{target_date} 冇市 / 冇數據，試下揀返交易日")
        else:
            close_1610 = float(daily_row["Close"].iloc[-1])
            idx_1610 = pd.Timestamp(target_date.strftime("%Y-%m-%d") + " 16:10:00").tz_localize("Asia/Hong_Kong")
            prices.loc[idx_1610] = close_1610
            prices = prices.sort_index()

            avg = prices.mean()
            st.metric(f"EAS ({len(prices)}/66) - {target_date}", f"{avg:.2f}")
            st.write(f"最高: {prices.max():.2f}  最低: {prices.min():.2f}  16:10: {close_1610:.2f}")
            st.dataframe(prices, use_container_width=True)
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
        # 要攞多幾日，先搵到 27/11 嗰日
        df = yf.download("^HSI", period="5d", interval="5m", progress=False, auto_adjust=True)
        df_daily = yf.download("^HSI", period="5d", interval="1d", progress=False, auto_adjust=True)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        if isinstance(df_daily.columns, pd.MultiIndex):
            df_daily.columns = df_daily.columns.get_level_values(0)

        df.index = df.index.tz_convert("Asia/Hong_Kong")
        df_daily.index = df_daily.index.tz_convert("Asia/Hong_Kong")

        today = df[df.index.date == target_date]
        today = today[today.index.strftime("%H:%M").isin(keep_times)]
        prices = today["Close"].dropna()

        # 搵返嗰日嘅收市價做 16:10
        daily_row = df_daily[df_daily.index.date == target_date]
        if len(daily_row) == 0:
            st.error(f"{target_date} 冇市 / 冇數據，試下揀返交易日")
        else:
            close_1610 = float(daily_row["Close"].iloc[-1])
            idx_1610 = pd.Timestamp(target_date.strftime("%Y-%m-%d") + " 16:10:00").tz_localize("Asia/Hong_Kong")
            prices.loc[idx_1610] = close_1610
            prices = prices.sort_index()

            avg = prices.mean()
            st.metric(f"EAS ({len(prices)}/66) - {target_date}", f"{avg:.2f}")
            st.write(f"最高: {prices.max():.2f}  最低: {prices.min():.2f}  16:10: {close_1610:.2f}")
            st.dataframe(prices, use_container_width=True)
