import streamlit as st
import yfinance as yf
import pandas as pd
import requests
from datetime import date

st.set_page_config(page_title="恒指 EAS", page_icon="📈")
st.title("恒指 EAS 計算")

target_date = st.date_input("揀返要計嗰日", value=date.today())

manual_close = st.number_input(
    "16:10 收市價 (自動搵到就唔使填，自動搵唔到先填)",
    value=0.0, step=0.01, format="%.2f"
)

def get_close_eastmoney(target_date):
    # 東方財富：恒指 secid = 100.HSI，自動攞日線收市價
    try:
        d = pd.Timestamp(target_date)
        beg = (d - pd.Timedelta(days=10)).strftime("%Y%m%d")
        end = (d + pd.Timedelta(days=2)).strftime("%Y%m%d")
        url = "https://push2his.eastmoney.com/api/qt/stock/kline/get"
        params = {
            "secid": "100.HSI",
            "klt": "101",  # 日線
            "fqt": "1",
            "beg": beg,
            "end": end,
            "fields1": "f1,f2,f3,f4,f5",
            "fields2": "f51,f52,f53,f54,f55,f56,f57",
        }
        r = requests.get(url, params=params, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        data = r.json().get("data")
        if not data or "klines" not in data:
            return None
        for k in data["klines"]:
            # 格式：日期,開,收,高,低,成交量...
            parts = k.split(",")
            if parts[0] == d.strftime("%Y-%m-%d"):
                return float(parts[2])  # 收市價
    except Exception:
        pass
    return None

def get_close_yahoo(target_date):
    # 後備：Yahoo
    try:
        start = pd.Timestamp(target_date) - pd.Timedelta(days=7)
        end = pd.Timestamp(target_date) + pd.Timedelta(days=2)
        tk = yf.Ticker("^HSI")
        dh = tk.history(start=start, end=end, auto_adjust=True)
        if dh is not None and len(dh) > 0:
            if dh.index.tz is None:
                dh.index = dh.index.tz_localize("Asia/Hong_Kong")
            else:
                dh.index = dh.index.tz_convert("Asia/Hong_Kong")
            dh_idx = dh.index.normalize()
            row = dh[dh_idx.date == target_date]
            if len(row) > 0:
                return float(row["Close"].iloc[-1])
    except Exception:
        pass
    return None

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
        start = pd.Timestamp(target_date) - pd.Timedelta(days=7)
        end = pd.Timestamp(target_date) + pd.Timedelta(days=2)

        # 1. 攞 5分鐘數據
        df = yf.download("^HSI", start=start, end=end, interval="5m", progress=False, auto_adjust=True)

        if df is None or len(df) == 0:
            st.error(f"{target_date} 冇市 / 攞唔到 5分鐘數據")
            st.stop()

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        if df.index.tz is None:
            df.index = df.index.tz_localize("Asia/Hong_Kong")
        else:
            df.index = df.index.tz_convert("Asia/Hong_Kong")

        # Yahoo 標籤係開市時間，+5分鐘先係嗰一刻嘅價
        df.index = df.index + pd.Timedelta(minutes=5)

        today = df[df.index.date == target_date]
        today = today[today.index.strftime("%H:%M").isin(keep_times)]
        prices = today["Close"].dropna()

        if len(prices) == 0:
            st.error(f"{target_date} 冇市 / 冇數據")
            st.stop()

        # 2. 時間鎖：今日未過 16:15，一律唔當收市
        now_hk = pd.Timestamp.now(tz="Asia/Hong_Kong")
        is_today = (pd.Timestamp(target_date).date() == now_hk.date())
        is_after_close = (now_hk.hour > 16) or (now_hk.hour == 16 and now_hk.minute >= 15)

        # 3. 攞 16:10 收市價：1.人手 2.東方財富 3.Yahoo
        close_1610 = None
        is_final = False
        source = ""

        if manual_close and manual_close > 0:
            close_1610 = float(manual_close)
            is_final = True
            source = "人手輸入"
        elif is_today and not is_after_close:
            # 今日仲未收市，唔好用任何自動收市價，Yahoo嗰個臨時價都唔用
            close_1610 = None
            is_final = False
        else:
            auto_close = get_close_eastmoney(target_date)
            if auto_close:
                close_1610 = auto_close
                is_final = True
                source = "東方財富自動"
            else:
                auto_close2 = get_close_yahoo(target_date)
                if auto_close2:
                    close_1610 = auto_close2
                    is_final = True
                    source = "Yahoo自動"

        if not is_final:
            st.warning("未收市 / 自動搵唔到收市價，上面嗰格人手入返就得")

        # 4. 只有真收市先加 16:10，唔加假價
        if is_final:
            idx_1610 = pd.Timestamp(target_date.strftime("%Y-%m-%d") + " 16:10:00").tz_localize("Asia/Hong_Kong")
            prices.loc[idx_1610] = close_1610
        prices = prices.sort_index()

        avg = prices.mean()
        label = f"EAS ({len(prices)}/66) - {target_date}"
        if not is_final:
            label += " (臨時，未收市)"
        st.metric(label, f"{avg:.2f}")

        if is_final:
            st.write(f"最高: {prices.max():.2f}  最低: {prices.min():.2f}  16:10: {close_1610:.2f} ({source})")
        else:
            st.write(f"最高: {prices.max():.2f}  最低: {prices.min():.2f}  16:10: 未收市")

        st.dataframe(prices, use_container_width=True)
