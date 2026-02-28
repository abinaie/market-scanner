# Market Scanner

A Python-based trading opportunity scanner that analyzes multiple signals to surface actionable short-term trades.

## Features

**Four Signal Types:**
1. **Sector Momentum Rotation** - Identifies bullish/bearish sector trends using 11 sector ETFs
2. **Small-Cap Momentum** - Screens Russell 2000 stocks for breakout patterns
3. **Earnings Volatility** - Flags stocks with upcoming earnings and elevated implied volatility
4. **Short-Dated Options Activity** - Detects unusual options volume vs. open interest

**Two Operating Modes:**
- **Phase 1**: Manual CLI scan with terminal output and CSV export
- **Phase 2**: Automated scheduler with desktop + email alerts

## Requirements

- Python 3.11+
- Tradier API account (free sandbox or live account)
- Gmail account (for email alerts)

## Installation

1. Clone or navigate to the project directory:
```bash
cd market_scanner
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables:
```bash
cp .env.example .env
```

Edit `.env` and add your credentials:
- **TRADIER_API_KEY**: Get from [Tradier Developer Portal](https://developer.tradier.com/)
  - Sign up at https://developer.tradier.com/
  - Create an application
  - Copy your API key (sandbox or live)
- **Email settings**: Use Gmail SMTP with an [App Password](https://support.google.com/accounts/answer/185833)

## Getting a Tradier API Key

1. Go to https://developer.tradier.com/
2. Click "Sign Up" and create a free account
3. Verify your email address
4. Navigate to "My Applications" in the developer dashboard
5. Click "Create Application"
6. Fill in application details (name, description, etc.)
7. Once created, you'll see your API Access Token
8. Copy the token and paste into your `.env` file as `TRADIER_API_KEY`

**Sandbox vs. Production:**
- Sandbox: Free, delayed data, good for testing
- Production: Real-time data, requires funded brokerage account

For testing, the sandbox environment is sufficient.

## Usage

### Phase 1: Manual CLI Scan

Run a one-time scan from the terminal:

```bash
python scan.py
```

**Output:**
- Formatted table in terminal showing all opportunities
- Timestamped CSV saved to `output/` directory

**Example Output:**
```
=== Market Scanner ===
Scan started at 2024-03-15 10:30:00

Running Sector Momentum scan...
Found 4 sector opportunities

Running Small-Cap Momentum scan...
Found 12 small-cap opportunities

Running Earnings Volatility scan...
Found 3 earnings opportunities

Merging signals and enriching with options data...

================================================================================
RESULTS
================================================================================

+--------+------------------------------------------+-----------+------------------------+-----------------+--------------+
| Ticker | Signals                                  | Direction | Suggested Option       | Current Price   | Confidence   |
+========+==========================================+===========+========================+=================+==============+
| XLK    | Sector Momentum (Bullish)                | Buy       | Call $175 (2024-03-22) | $172.50         | ⭐⭐⭐         |
+--------+------------------------------------------+-----------+------------------------+-----------------+--------------+

Results saved to: output/scan_20240315_103000.csv

Scan completed at 2024-03-15 10:32:15
Total opportunities: 15
```

### Phase 2: Background Scheduler

Start the automated scanner that runs every 30 minutes during market hours:

```bash
python scheduler.py
```

**Behavior:**
- Runs Mon-Fri, 9:30 AM - 4:00 PM Eastern Time
- Scans every 30 minutes
- Sends desktop notifications for all new opportunities
- Sends email alerts for 2+ star confidence opportunities
- Runs silently in the background

**To stop the scheduler:**
Press `Ctrl+C`

**To run in background (macOS/Linux):**
```bash
nohup python scheduler.py > scanner.log 2>&1 &
```

## Project Structure

```
market_scanner/
├── scan.py                     # Phase 1 CLI tool
├── scheduler.py                # Phase 2 background runner
├── signals/
│   ├── __init__.py
│   ├── sector_momentum.py      # Sector ETF momentum ranking
│   ├── small_cap.py            # Russell 2000 breakout screening
│   ├── earnings_volatility.py  # Earnings + IV analysis
│   └── options_activity.py     # Unusual options volume detection
├── alerts/
│   ├── __init__.py
│   ├── desktop.py              # macOS desktop notifications
│   └── email_alert.py          # SMTP email alerts
├── output/                     # CSV results directory
├── .env                        # Your credentials (not in git)
├── .env.example                # Template
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Signal Details

### 1. Sector Momentum Rotation
- Analyzes 11 sector ETFs (XLK, XLF, XLE, XLV, XLY, XLP, XLI, XLB, XLRE, XLU, XLC)
- Calculates 1-month and 3-month returns
- Flags top 2 (bullish) and bottom 2 (bearish)

### 2. Small-Cap Momentum
- Screens ~100 liquid Russell 2000 stocks
- Identifies 20-day price highs with above-average volume
- Flags breakout candidates

### 3. Earnings Volatility
- Checks popular stocks for earnings within 5 days
- Pulls implied volatility from Tradier options chains
- Flags IV Rank > 50% as elevated

### 4. Short-Dated Options
- Analyzes nearest weekly options chain for flagged stocks
- Identifies volume > open interest (unusual activity)
- Suggests strike and expiry

## Confidence Scoring

- **⭐ (1 star)**: 1 signal triggered
- **⭐⭐ (2 stars)**: 2 signals aligned - triggers email alert
- **⭐⭐⭐ (3 stars)**: 3+ signals aligned - highest confidence

## Troubleshooting

**"TRADIER_API_KEY not found"**
- Ensure `.env` file exists and contains `TRADIER_API_KEY=...`
- Check for typos in variable name

**"Error fetching data"**
- Verify API key is valid
- Check internet connection
- Sandbox keys may have rate limits

**Desktop notifications not working**
- Ensure `plyer` is installed
- macOS may require notification permissions for Terminal/Python

**Email alerts not sending**
- Verify Gmail App Password (not your regular password)
- Check SMTP settings in `.env`
- Ensure "Less secure app access" is NOT enabled (use App Password instead)

**yfinance data issues**
- yfinance occasionally has rate limits or service disruptions
- Wait a few minutes and retry

## Disclaimer

This tool is for educational purposes. Not financial advice. Trading involves risk. Always do your own research and consult a financial advisor before making investment decisions.

## License

MIT
