import yfinance as yf
import pandas as pd
import time

tickers = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "ICICIBANK.NS", "INFY.NS",
    "SBIN.NS", "BHARTIARTL.NS", "ITC.NS", "LT.NS", "KOTAKBANK.NS",
    "AXISBANK.NS", "HINDUNILVR.NS", "BAJFINANCE.NS", "MARUTI.NS", "SUNPHARMA.NS",
    "TITAN.NS", "ULTRACEMCO.NS", "ASIANPAINT.NS", "NESTLEIND.NS", "WIPRO.NS",
    "ADANIENT.NS", "ADANIPORTS.NS", "NTPC.NS", "POWERGRID.NS", "M&M.NS",
    "TATASTEEL.NS", "JSWSTEEL.NS", "TECHM.NS", "HCLTECH.NS", "GRASIM.NS",
    "COALINDIA.NS", "BAJAJFINSV.NS", "DRREDDY.NS", "CIPLA.NS", "BRITANNIA.NS",
    "EICHERMOT.NS", "HEROMOTOCO.NS", "BAJAJ-AUTO.NS", "DIVISLAB.NS", "APOLLOHOSP.NS",
    "TATACONSUM.NS", "SBILIFE.NS", "HDFCLIFE.NS", "INDUSINDBK.NS", "SHRIRAMFIN.NS",
    "TMPV.NS", "TMCVL.NS", "BPCL.NS", "ONGC.NS", "UPL.NS"
]
all_data = {}

for t in tickers:
    try:
        df = yf.Ticker(t).history(period="1y", interval="1d")
        if df.empty:
            print(f"⚠️  {t}: no data returned, skipping")
            continue
        all_data[t] = df
        print(f"✅ {t}: {len(df)} rows pulled")
    except Exception as e:
        print(f"❌ {t}: failed — {e}")
    time.sleep(1)  # avoid rate limiting

# Combine into one long-format dataframe (better for DB storage later)
combined = []
for ticker, df in all_data.items():
    df = df.reset_index()
    df["Ticker"] = ticker
    combined.append(df)

result = pd.concat(combined, ignore_index=True)
result.to_csv("sample_pull.csv", index=False)
print(f"\nSaved sample_pull.csv — {result.shape[0]} rows, {result['Ticker'].nunique()} tickers")
print(result.head())