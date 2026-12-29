import requests
import pandas as pd

BASE = "https://fapi.binance.com"
S = requests.Session()
S.headers["User-Agent"] = "CryptoPilot-Futures-AI/1.0"

def get(path, params):
    r = S.get(BASE + path, params=params, timeout=12)
    r.raise_for_status()
    return r.json()

def candles(symbol, interval, limit=250):
    raw = get("/fapi/v1/klines", {"symbol": symbol, "interval": interval, "limit": limit})
    cols = ["open_time","open","high","low","close","volume","close_time","qv","trades","tbv","tqv","ignore"]
    df = pd.DataFrame(raw, columns=cols)
    for c in ["open","high","low","close","volume"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["close_time"] = pd.to_datetime(df["close_time"], unit="ms", utc=True)
    return df.iloc[:-1].reset_index(drop=True)  # closed candles only

def funding_rate(symbol):
    return float(get("/fapi/v1/premiumIndex", {"symbol": symbol}).get("lastFundingRate", 0))

def open_interest(symbol):
    return float(get("/fapi/v1/openInterest", {"symbol": symbol}).get("openInterest", 0))
