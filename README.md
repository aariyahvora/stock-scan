# Stock Scan

A free web app for researching US and NSE stocks. It updates on weekdays using closing prices and highlights stocks that match common chart patterns.

**Live site:** https://aariyahvora.github.io/stock-scan/

> For research and learning only. This is not investment advice. A matched setup is not a buy or sell signal.

## Features

- US, NSE and NSE F&O stock lists, with search, filters and sorting
- F&O lot sizes
- AI chat that explains a stock's price data in simple language

## Setups

| Setup | Meaning |
| --- | --- |
| 20-day breakout | Close is above every close of the previous 20 sessions |
| Bull flag | Rise of over 10% in 10 sessions, then 5 sessions in a tight range |
| Bearish flag | Fall of over 10% in 10 sessions, then 5 sessions in a tight range |
| Reclaimed average | Close is back above the 20-day average |
| Oversold | RSI (14) is under 30 |
| Oversold bounce | RSI was under 30 the day before, then the price closed higher |

## Using the chat

1. Get a free API key at https://console.groq.com/keys
2. Open **Chat**, search a stock symbol and select it.
3. Paste the key and tap **Save key**. It is stored in your browser only.

Never add your API key to this repository. Free usage limits apply.

## Updates

GitHub Actions runs the scan on weekdays, scheduled for about 5:00 PM and 4:00 AM IST (runs can be late). To update manually, go to **Actions → Daily scan → Run workflow**. Run it after changing any file, too.

## Files

| File | Purpose |
| --- | --- |
| `index.html` | The website |
| `run.py` | Runs the scans, adds the bearish flag and F&O list |
| `scan.py` | Scanner from day-trader-skill |
| `scan_nse.py` | NSE support |
| `EQUITY_L.csv` | NSE stock list |
| `fo_mktlots.csv` | NSE F&O list and lot sizes |
| `.github/workflows/scan.yml` | Schedule and publishing |

## Maintenance

- Replace `EQUITY_L.csv` and `fo_mktlots.csv` with fresh copies from NSE about once a month.
- If the data date stops changing, check the **Actions** tab and re-enable the workflow if needed.
- The scanner's market holiday calendar covers 2026 and 2027 for US markets.

## Limitations

- Prices come from Yahoo Finance's unofficial endpoints and may be delayed, missing or blocked.
- F&O prices are the underlying share prices, not futures or option premiums. Index contracts are not included.
- The chat has no news or company results, and its answers can be wrong.

## Credits

The scanner is adapted from [day-trader-skill](https://github.com/Jakeschincariol/day-trader-skill) by Jake Schincariol, under the MIT License. See `LICENSE`.
