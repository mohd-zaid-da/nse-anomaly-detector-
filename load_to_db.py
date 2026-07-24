import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

# --- CONNECTION SETTINGS ---
DB_CONFIG = {
    "host": "ep-weathered-firefly-ay7uxq4i.c-5.us-east-2.aws.neon.tech",
    "port": 5432,
    "dbname": "neondb",
    "user": "neondb_owner",
    "password": "npg_asrW6xpVBgh5",
    "sslmode": "require"
}
# --- LOAD CSV ---
df = pd.read_csv("sample_pull.csv")

# Keep only the columns our table needs, rename to match
df = df.rename(columns={
    "Date": "date",
    "Open": "open",
    "High": "high",
    "Low": "low",
    "Close": "close",
    "Volume": "volume",
    "Ticker": "ticker"
})

df["date"] = pd.to_datetime(df["date"]).dt.date  # strip timezone/time, keep date only

records = df[["ticker", "date", "open", "high", "low", "close", "volume"]].values.tolist()

# --- INSERT INTO POSTGRES ---
conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()

insert_query = """
    INSERT INTO stock_prices (ticker, date, open, high, low, close, volume)
    VALUES %s
    ON CONFLICT (ticker, date) DO NOTHING
"""

execute_values(cur, insert_query, records)
conn.commit()

cur.execute("SELECT COUNT(*) FROM stock_prices")
total_rows = cur.fetchone()[0]
print(f"✅ Insert complete. Total rows now in stock_prices: {total_rows}")

cur.close()
conn.close()