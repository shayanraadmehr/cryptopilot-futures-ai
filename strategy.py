from dataclasses import dataclass
from indicators import enrich

@dataclass
class Signal:
    symbol: str
    side: str
    entry: float
    stop: float
    tp1: float
    tp2: float
    score: int
    reasons: list
    funding: float
    oi: float
    candle_time: str

def analyze(symbol, df5, df15, funding, oi):
    a, b = enrich(df5), enrich(df15)
    if len(a) < 205 or len(b) < 205:
        return None
    r, t = a.iloc[-1], b.iloc[-1]
    needed = ["rsi", "atr", "vol_sma20"]
    if r[needed].isna().any() or t["ema200"] != t["ema200"] or r["atr"] <= 0:
        return None

    long_checks = [
        (t.ema20 > t.ema50 > t.ema200, "روند ۱۵ دقیقه‌ای صعودی"),
        (r.close > r.ema20 > r.ema50, "قیمت بالای EMA20 و EMA50"),
        (50 <= r.rsi <= 72, "RSI تأییدکننده مومنتوم صعودی"),
        (r.macd > r.macd_signal, "MACD صعودی"),
        (r.volume > r.vol_sma20, "حجم بالاتر از میانگین"),
    ]
    short_checks = [
        (t.ema20 < t.ema50 < t.ema200, "روند ۱۵ دقیقه‌ای نزولی"),
        (r.close < r.ema20 < r.ema50, "قیمت زیر EMA20 و EMA50"),
        (28 <= r.rsi <= 50, "RSI تأییدکننده مومنتوم نزولی"),
        (r.macd < r.macd_signal, "MACD نزولی"),
        (r.volume > r.vol_sma20, "حجم بالاتر از میانگین"),
    ]
    ls, ss = sum(bool(x[0]) for x in long_checks)*20, sum(bool(x[0]) for x in short_checks)*20
    if max(ls, ss) < 70 or ls == ss:
        return None
    side, score, checks = ("LONG", ls, long_checks) if ls > ss else ("SHORT", ss, short_checks)
    reasons = [reason for ok, reason in checks if ok]
    entry, dist = float(r.close), 1.5*float(r.atr)
    if side == "LONG":
        stop, tp1, tp2 = entry-dist, entry+2*dist, entry+3*dist
    else:
        stop, tp1, tp2 = entry+dist, entry-2*dist, entry-3*dist
    return Signal(symbol, side, entry, stop, tp1, tp2, score, reasons, funding, oi, str(r.close_time))
