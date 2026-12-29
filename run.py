#!/usr/bin/env python3
"""python3 run.py us | nse  -> scan that lists every stock and adds a bearish flag."""
import csv, json, os, sys
import scan as S

market = sys.argv[1]
if market == "nse":
    import scan_nse as N  # India hours, tickers and rupees

find, daily = S.find_setups, S.scan_daily
S.SETUPS = list(S.SETUPS) + [("bear_flag", "bear flag")]
S.LABEL = dict(S.SETUPS)

def find_setups(c):
    tags, nums = find(c)
    flag = c[-5:]
    # mirror of the bull flag: down over 10% in 10 sessions, then 5 tight closes
    if c[-6] / c[-16] - 1 < -0.10 and (max(flag) - min(flag)) / c[-1] < 0.05:
        tags = tags + ["bear_flag"]
    return tags, nums

def scan_daily(data, symbols, now, min_price, min_volume):
    hits, counts, last = daily(data, symbols, now, min_price, min_volume)
    seen = {h["symbol"] for h in hits}
    for sym in sorted(symbols):
        s = data.get(sym)
        bars = S.daily_closes(s, now) if s and sym not in seen else []
        if not bars:
            continue
        vol = (s.get("meta") or {}).get("regularMarketVolume")
        rsi = round(S.rsi([c for _, c in bars]), 1) if len(bars) >= S.MIN_DAILY_BARS else None
        hits.append({"symbol": sym, "setups": [], "price": round(bars[-1][1], 2), "rsi": rsi,
                     "close_date": bars[-1][0].isoformat(), "volume": vol})
    for h in hits:  # figures the chatbot is allowed to quote
        c = [x for _, x in S.daily_closes(data[h["symbol"]], now)]
        if not c:
            continue
        pct = lambda n: round((c[-1] / c[-n - 1] - 1) * 100, 1) if len(c) > n else None
        avg = lambda n: round(sum(c[-n:]) / n, 2) if len(c) >= n else None
        h["stats"] = {"change_1d_pct": pct(1), "change_5d_pct": pct(5), "change_20d_pct": pct(20),
                      "avg_20d": avg(20), "avg_50d": avg(50),
                      "high_close_3mo": round(max(c), 2), "low_close_3mo": round(min(c), 2)}
    return hits, counts, last

S.find_setups, S.scan_daily = find_setups, scan_daily

if market == "us":
    sys.exit(S.main(["universe"]) or S.main(["daily", "--show", "0"]) and 0)

with open("EQUITY_L.csv", encoding="utf-8-sig") as fh:
    rows = [{k.strip(): v.strip() for k, v in r.items() if k} for r in csv.DictReader(fh)]
os.makedirs("trader", exist_ok=True)
with open(N.UNIVERSE, "w") as fh:
    fh.writelines("%s.NS|%s\n" % (r["SYMBOL"], r["NAME OF COMPANY"]) for r in rows)
S.main(["daily", "--universe", N.UNIVERSE, "--out", "trader/watchlist_nse.json",
        "--min-price", "20", "--min-volume", "100000", "--show", "0"])

# F&O tab: the NSE stocks that have futures and options, with lot size
lots = {}
with open("fo_mktlots.csv", encoding="utf-8-sig") as fh:
    for r in csv.reader(fh):
        r = [x.strip() for x in r]
        if len(r) > 2 and r[2].isdigit():
            lots[r[1] + ".NS"] = int(r[2])
with open("trader/watchlist_nse.json") as fh:
    doc = json.load(fh)
doc["hits"] = [dict(h, lot=lots[h["symbol"]]) for h in doc["hits"] if h["symbol"] in lots]
doc["scanned"] = len(doc["hits"])
if not doc["hits"]:
    sys.exit("No F&O stocks matched: check fo_mktlots.csv")
with open("trader/watchlist_fo.json", "w") as fh:
    json.dump(doc, fh)
