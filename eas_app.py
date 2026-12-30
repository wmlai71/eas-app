import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import date

st.set_page_config(page_title="恒指 EAS", page_icon="📈")
st.title("恒指 EAS 計算")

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
        start = pd.Timestamp(target_date) - pd.Timedelta(days=7)
        end = pd.Timestamp(target_date) + pd.Timedelta(days=2)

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

        df.index = df.index + pd.Timedelta(minutes=5)

        today = df[df.index.date == target_date]
        today = today[today.index.strftime("%H:%M").isin(keep_times)]
        prices = today["Close"].dropna()

        if len(prices) == 0:
            st.error(f"{target_date} 冇市 / 冇數據")
        else:
            # 改咗：唔用 download 攞日線，改用 Ticker.history 攞收市價
            close_1610 = None
            is_final = False
            try:
                tk = yf.Ticker("^HSI")
                dh = tk.history(start=start, end=end, auto_adjust=True)
                if len(dh) > 0:
                    if dh.index.tz is None:
                        dh.index = dh.index.tz_localize("Asia/Hong_Kong")
                    else:
                        dh.index = dh.index.tz_convert("Asia/Hong_Kong")
                    dh_idx = dh.index.normalize()
                    row = dh[dh_idx.date == target_date]
                    if len(row) > 0:
                        close_1610 = float(row["Close"].iloc[-1])
                        is_final = True
            except Exception as e:
                pass

            # 如果自動都攞唔到，俾你人手入 16:10
            if not is_final:
                st.warning("自動攞唔到日線收市價，你去港交所 / 富途睇返嗰日收市價，人手入返去就得")
                manual = st.number_input("人手輸入 16:10 收市價 (唔知就留空)", value=0.0, step=0.01)
                if manual > 0:
                    close_1610 = float(manual)
                    is_final = True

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
                st.write(f"最高: {prices.max():.2f}  最低: {prices.min():.2f}  16:10: {close_1610:.2f}")
            else:
                st.write(f"最高: {prices.max():.2f}  最低: {prices.min():.2f}  16:10: 未收市")
            st.dataframe(prices, use_container_width=True)
