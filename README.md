# NSE Anomaly Detector 📈

Statistical anomaly detection on NSE (National Stock Exchange) stock data using z-scores and hypothesis testing — with an interactive Streamlit dashboard to explore flagged anomalies.

## Overview

This project scrapes NSE stock data from the web, stores it for analysis, and applies statistical methods (z-score based outlier detection + hypothesis testing) to flag unusual price/volume movements. Results are stored and can be explored interactively through a Streamlit dashboard.

## Features

- 🕸️ Web scraping pipeline to pull raw NSE stock data into CSV
- 🗄️ Database loading for structured storage and querying
- 📊 Z-score based statistical anomaly detection
- 🧪 Hypothesis testing to validate significance of detected anomalies
- 📉 Interactive Streamlit dashboard to visualize and explore anomalies

## Tech Stack

- **Language:** Python
- **Data Analysis:** Pandas, NumPy
- **Statistics:** Hypothesis Testing, Z-scores
- **Dashboard:** Streamlit
- **Database:** MySQL / PostgreSQL

## Project Structure

```
nse-anomaly-detector/
├── app.py                # Streamlit dashboard
├── detect_anomalies.py   # Core z-score anomaly detection logic
├── hypothesis_test.py    # Statistical hypothesis testing
├── load_to_db.py         # Loads scraped data into the database
├── test_pull.py          # Web scraping script for NSE stock data
├── sample_pull.csv       # Sample scraped raw data
├── anomalies.csv         # Output: detected anomalies
├── requirements.txt      # Python dependencies
└── .gitignore
```

## How It Works

1. **Scrape** — `test_pull.py` scrapes stock data from the NSE website and saves it as CSV.
2. **Load** — `load_to_db.py` loads the scraped data into a database for structured storage.
3. **Detect** — `detect_anomalies.py` computes z-scores to flag statistically unusual data points.
4. **Validate** — `hypothesis_test.py` applies hypothesis testing to confirm the significance of flagged anomalies.
5. **Visualize** — `app.py` runs a Streamlit dashboard to explore the results interactively.

## Installation

```bash
git clone https://github.com/mohd-zaid-da/nse-anomaly-detector.git
cd nse-anomaly-detector
pip install -r requirements.txt
```

## Usage

```bash
# 1. Scrape fresh NSE data
python test_pull.py

# 2. Load data into the database
python load_to_db.py

# 3. Run anomaly detection
python detect_anomalies.py

# 4. Run hypothesis testing
python hypothesis_test.py

# 5. Launch the dashboard
streamlit run app.py
```

## Author

**Mohd Zaid**
Data Analyst | Power BI · SQL · Python
[LinkedIn](mohd-zaid-da) ]
