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

conn = psycopg2.connect(**DB_CONFIG)
df = pd.read_sql("SELECT * FROM stock_prices ORDER BY ticker, date", conn)
conn.close()

df["date"] = pd.to_datetime(df["date"])

# --- Recompute the same features as before ---
df["daily_return"] = df.groupby("ticker")["close"].pct_change()
df["vol_mean_20"] = df.groupby("ticker")["volume"].transform(lambda x: x.rolling(20).mean())
df["vol_std_20"] = df.groupby("ticker")["volume"].transform(lambda x: x.rolling(20).std())
df["volume_zscore"] = (df["volume"] - df["vol_mean_20"]) / df["vol_std_20"]
df["ret_mean_20"] = df.groupby("ticker")["daily_return"].transform(lambda x: x.rolling(20).mean())
df["ret_std_20"] = df.groupby("ticker")["daily_return"].transform(lambda x: x.rolling(20).std())
df["return_zscore"] = (df["daily_return"] - df["ret_mean_20"]) / df["ret_std_20"]
df["is_anomaly"] = (df["volume_zscore"].abs() > 2.5) | (df["return_zscore"].abs() > 2.5)

# --- Next-day return for every row (shift return back by 1 within each ticker) ---
df["next_day_return"] = df.groupby("ticker")["daily_return"].shift(-1)

# --- Split into two groups ---
anomaly_next_returns = df.loc[df["is_anomaly"] == True, "next_day_return"].dropna()
normal_next_returns = df.loc[df["is_anomaly"] == False, "next_day_return"].dropna()

print(f"Anomaly-day group size: {len(anomaly_next_returns)}")
print(f"Normal-day group size: {len(normal_next_returns)}")
print(f"\nMean next-day return after ANOMALY day: {anomaly_next_returns.mean()*100:.4f}%")
print(f"Mean next-day return after NORMAL day:  {normal_next_returns.mean()*100:.4f}%")
print(f"\nStd dev after ANOMALY day: {anomaly_next_returns.std()*100:.4f}%")
print(f"Std dev after NORMAL day:  {normal_next_returns.std()*100:.4f}%")

# --- Two-sample t-test (Welch's, unequal variance assumed) ---
t_stat, p_value = stats.ttest_ind(anomaly_next_returns, normal_next_returns, equal_var=False)

print(f"\n--- HYPOTHESIS TEST RESULT ---")
print(f"t-statistic: {t_stat:.4f}")
print(f"p-value: {p_value:.4f}")

alpha = 0.05
if p_value < alpha:
    print(f"✅ Result is statistically significant (p < {alpha}).")
    print("   Anomaly days DO show a meaningfully different next-day return pattern.")
else:
    print(f"❌ Result is NOT statistically significant (p >= {alpha}).")
    print("   No strong evidence anomaly days predict next-day return direction.")