import sqlite3
from datetime import datetime, timezone

DB = "cryptopilot.db"

def init_db():
    with sqlite3.connect(DB) as c:
        c.execute("CREATE TABLE IF NOT EXISTS signals (id INTEGER PRIMARY KEY, symbol TEXT, side TEXT, created TEXT, entry REAL, stop REAL, tp1 REAL, tp2 REAL, score INTEGER, candle TEXT)")

def recent(symbol, side, minutes):
    with sqlite3.connect(DB) as c:
        row = c.execute("SELECT created FROM signals WHERE symbol=? AND side=? ORDER BY id DESC LIMIT 1", (symbol, side)).fetchone()
    if not row:
        return False
    then = datetime.fromisoformat(row[0])
    return (datetime.now(timezone.utc)-then).total_seconds() < minutes*60

def save(s):
    with sqlite3.connect(DB) as c:
        c.execute("INSERT INTO signals(symbol,side,created,entry,stop,tp1,tp2,score,candle) VALUES(?,?,?,?,?,?,?,?,?)",
                  (s.symbol,s.side,datetime.now(timezone.utc).isoformat(),s.entry,s.stop,s.tp1,s.tp2,s.score,s.candle_time))
