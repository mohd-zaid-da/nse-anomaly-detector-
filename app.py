import streamlit as st
import pandas as pd
import psycopg2
from scipy import stats
import plotly.graph_objects as go

st.set_page_config(page_title="NSE Anomaly Detector", layout="wide")

DB_CONFIG = {
    "host": st.secrets["DB_HOST"],
    "port": st.secrets["DB_PORT"],
    "dbname": st.secrets["DB_NAME"],
    "user": st.secrets["DB_USER"],
    "password": st.secrets["DB_PASSWORD"],
    "sslmode": "require"
}
@st.cache_data
def load_data():
    conn = psycopg2.connect(**DB_CONFIG)
    df = pd.read_sql("SELECT * FROM stock_prices ORDER BY ticker, date", conn)
    conn.close()
    df["date"] = pd.to_datetime(df["date"])

    df["daily_return"] = df.groupby("ticker")["close"].pct_change()
    df["vol_mean_20"] = df.groupby("ticker")["volume"].transform(lambda x: x.rolling(20).mean())
    df["vol_std_20"] = df.groupby("ticker")["volume"].transform(lambda x: x.rolling(20).std())
    df["volume_zscore"] = (df["volume"] - df["vol_mean_20"]) / df["vol_std_20"]
    df["ret_mean_20"] = df.groupby("ticker")["daily_return"].transform(lambda x: x.rolling(20).mean())
    df["ret_std_20"] = df.groupby("ticker")["daily_return"].transform(lambda x: x.rolling(20).std())
    df["return_zscore"] = (df["daily_return"] - df["ret_mean_20"]) / df["ret_std_20"]
    df["is_anomaly"] = (df["volume_zscore"].abs() > 2.5) | (df["return_zscore"].abs() > 2.5)
    df["next_day_return"] = df.groupby("ticker")["daily_return"].shift(-1)
    return df

df = load_data()

st.title("📊 NSE Stock Anomaly Detector")
st.caption("Statistical anomaly detection on Indian equities using rolling z-scores and hypothesis testing")

# --- SIDEBAR ---
tickers = sorted(df["ticker"].unique())
selected_ticker = st.sidebar.selectbox("Select a stock", tickers)

stock_df = df[df["ticker"] == selected_ticker].sort_values("date")

# --- TOP METRICS ---
col1, col2, col3 = st.columns(3)
col1.metric("Total Trading Days", len(stock_df))
col2.metric("Anomalies Detected", int(stock_df["is_anomaly"].sum()))
col3.metric("Anomaly Rate", f"{stock_df['is_anomaly'].mean()*100:.2f}%")

# --- PRICE CHART WITH ANOMALIES HIGHLIGHTED ---
st.subheader(f"{selected_ticker} — Price Chart with Anomalies")

fig = go.Figure()
fig.add_trace(go.Scatter(x=stock_df["date"], y=stock_df["close"], mode="lines", name="Close Price", line=dict(color="#4C9AFF")))

anomaly_points = stock_df[stock_df["is_anomaly"] == True]
fig.add_trace(go.Scatter(
    x=anomaly_points["date"], y=anomaly_points["close"],
    mode="markers", name="Anomaly",
    marker=dict(color="red", size=9, symbol="x")
))

fig.update_layout(height=450, xaxis_title="Date", yaxis_title="Close Price (₹)", hovermode="x unified")
st.plotly_chart(fig, use_container_width=True)

# --- HYPOTHESIS TEST SECTION (whole dataset, not just this stock) ---
st.subheader("📈 Hypothesis Test: Do anomaly days predict next-day returns?")

anomaly_next = df.loc[df["is_anomaly"] == True, "next_day_return"].dropna()
normal_next = df.loc[df["is_anomaly"] == False, "next_day_return"].dropna()
t_stat, p_value = stats.ttest_ind(anomaly_next, normal_next, equal_var=False)

colA, colB, colC = st.columns(3)
colA.metric("Mean Next-Day Return (Anomaly)", f"{anomaly_next.mean()*100:.3f}%")
colB.metric("Mean Next-Day Return (Normal)", f"{normal_next.mean()*100:.3f}%")
colC.metric("p-value", f"{p_value:.4f}")

if p_value < 0.05:
    st.success(f"✅ Statistically significant (p < 0.05) — anomaly days show a meaningfully different next-day return pattern.")
else:
    st.warning(f"❌ Not statistically significant (p = {p_value:.4f}) — no reliable evidence that anomalies predict next-day direction, consistent with weak-form market efficiency.")

# --- RECENT ANOMALIES TABLE ---
st.subheader("Recent Anomalies (All Stocks)")
recent_anomalies = df[df["is_anomaly"] == True].sort_values("date", ascending=False).head(20)
st.dataframe(
    recent_anomalies[["ticker", "date", "close", "daily_return", "volume", "volume_zscore", "return_zscore"]],
    use_container_width=True
)

st.caption("Built with Python, PostgreSQL, and Streamlit · Data: Yahoo Finance (NSE)")