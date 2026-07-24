import pandas as pd
import psycopg2
from scipy import stats

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "nse_anomaly",
    "user": "postgres",
    "password": "zaid@"   # <-- same password as before
}

# --- LOAD DATA FROM POSTGRES ---
conn = psycopg2.connect(**DB_CONFIG)
df = pd.read_sql("SELECT * FROM stock_prices ORDER BY ticker, date", conn)
conn.close()

df["date"] = pd.to_datetime(df["date"])

# --- CALCULATE DAILY RETURNS PER TICKER ---
df["daily_return"] = df.groupby("ticker")["close"].pct_change()

# --- ROLLING Z-SCORE FOR VOLUME (20-day window) ---
df["vol_mean_20"] = df.groupby("ticker")["volume"].transform(lambda x: x.rolling(20).mean())
df["vol_std_20"] = df.groupby("ticker")["volume"].transform(lambda x: x.rolling(20).std())
df["volume_zscore"] = (df["volume"] - df["vol_mean_20"]) / df["vol_std_20"]

# --- ROLLING Z-SCORE FOR PRICE RETURN (20-day window) ---
df["ret_mean_20"] = df.groupby("ticker")["daily_return"].transform(lambda x: x.rolling(20).mean())
df["ret_std_20"] = df.groupby("ticker")["daily_return"].transform(lambda x: x.rolling(20).std())
df["return_zscore"] = (df["daily_return"] - df["ret_mean_20"]) / df["ret_std_20"]

# --- FLAG ANOMALIES: volume or price move beyond 2.5 std deviations ---
df["is_anomaly"] = (df["volume_zscore"].abs() > 2.5) | (df["return_zscore"].abs() > 2.5)

anomalies = df[df["is_anomaly"] == True].copy()

print(f"Total rows analyzed: {len(df)}")
print(f"Anomalies flagged: {len(anomalies)} ({len(anomalies)/len(df)*100:.2f}%)")
print("\nSample anomalies:")
print(anomalies[["ticker", "date", "close", "daily_return", "volume", "volume_zscore", "return_zscore"]].sort_values("date", ascending=False).head(15))

anomalies.to_csv("anomalies.csv", index=False)
print("\nSaved anomalies.csv")