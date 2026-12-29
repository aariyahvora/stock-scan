#!/usr/bin/env python3
"""NSE daily scan. Put this next to scan.py; scan.py itself is not changed.
  python3 trader-scanner/scan_nse.py universe
  python3 trader-scanner/scan_nse.py daily
"""
import builtins, csv, datetime, io, os, sys, urllib.parse
import scan as S

URL = "https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv"
UNIVERSE = "trader/nse_universe.txt"
IST = datetime.timedelta(hours=5, minutes=30)

# 1. Dates and market hours: India instead of New York
S.to_eastern = lambda utc: utc.replace(tzinfo=None) + IST
S.session = lambda d: None if d.weekday() >= 5 else (datetime.time(9, 15), datetime.time(15, 30))

# 2. Yahoo tickers: keep ".NS" (scan.py turns "." into "-") and encode "&" as in M&M
S.to_yahoo = lambda sym: sym.upper()
S.spark_path = lambda symbols, rng, interval: "/v7/finance/spark?symbols=%s&range=%s&interval=%s" % (
    ",".join(urllib.parse.quote(s) for s in symbols), rng, interval)

# 3. Labels: rupees and IST
S.money = lambda x: "Rs {:,.2f}".format(x)
S.print = lambda *a, **k: builtins.print(
    *[str(v).replace(" ET, ", " IST, ").replace("($", "(Rs ") for v in a], **k)


# 4. Stock list: NSE's file instead of Nasdaq Trader's
def universe(path=None):
    if path:
        with open(path, encoding="utf-8-sig") as fh:
            text = fh.read()
    else:
        text = S.http_get(URL, timeout=60)
    rows = [{k.strip(): v.strip() for k, v in r.items() if k} for r in csv.DictReader(io.StringIO(text))]
    keep = [r for r in rows if r.get("SERIES") == "EQ"]
    if not keep:
        sys.exit("No stocks found: that does not look like EQUITY_L.csv")
    os.makedirs("trader", exist_ok=True)
    with open(UNIVERSE, "w", encoding="utf-8") as fh:
        for r in keep:
            fh.write("%s.NS|%s\n" % (r["SYMBOL"], r["NAME OF COMPANY"]))
    builtins.print("Wrote %s (%d NSE stocks)." % (UNIVERSE, len(keep)))


if __name__ == "__main__":
    cmd, rest = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if cmd == "universe":
        universe(rest[0] if rest else None)
    elif cmd == "daily":
        sys.exit(S.main(["daily", "--universe", UNIVERSE, "--out", "trader/watchlist_nse.json",
                         "--min-price", "20", "--min-volume", "100000"] + rest))
    else:
        sys.exit(__doc__)
