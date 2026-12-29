import pandas as pd

def enrich(df):
    x = df.copy()
    c = x.close
    for n in (20, 50, 200):
        x[f"ema{n}"] = c.ewm(span=n, adjust=False).mean()
    d = c.diff()
    gain = d.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
    loss = (-d.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    rs = gain / loss.replace(0, float("nan"))
    x["rsi"] = 100 - 100/(1+rs)
    macd = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
    x["macd"] = macd
    x["macd_signal"] = macd.ewm(span=9, adjust=False).mean()
    prev = c.shift(1)
    tr = pd.concat([x.high-x.low, (x.high-prev).abs(), (x.low-prev).abs()], axis=1).max(axis=1)
    x["atr"] = tr.ewm(alpha=1/14, adjust=False).mean()
    x["vol_sma20"] = x.volume.rolling(20).mean()
    return x
