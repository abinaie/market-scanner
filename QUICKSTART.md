# Quick Start Guide

## Setup (5 minutes)

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Configure credentials:**
```bash
cp .env.example .env
nano .env  # or use your preferred editor
```

Required in `.env`:
- `TRADIER_API_KEY` - Get from https://developer.tradier.com/
- `SMTP_USERNAME` - Your Gmail address
- `SMTP_PASSWORD` - Gmail App Password (https://support.google.com/accounts/answer/185833)
- `ALERT_EMAIL_TO` - Where to send alerts

3. **Test individual signals:**
```bash
python signals/sector_momentum.py
python signals/small_cap.py
python signals/earnings_volatility.py
python signals/options_activity.py
```

4. **Run full scan:**
```bash
python scan.py
```

5. **Start scheduler (optional):**
```bash
python scheduler.py
```

## Expected First Run

When you first run `python scan.py`, expect:
- 2-3 minutes execution time
- API calls to Tradier and yfinance
- Terminal output showing progress
- CSV file in `output/` folder

## Testing Without Real Keys

You can test the structure by:
1. Commenting out API calls temporarily
2. Using mock data
3. Running individual signal modules to see their logic

## Common First-Time Issues

- **Missing .env**: Copy .env.example to .env first
- **API errors**: Verify Tradier API key is correct
- **Import errors**: Run `pip install -r requirements.txt`
- **No data**: Some signals may return empty during off-hours or if no opportunities exist

## Next Steps

- Run during market hours (9:30 AM - 4 PM ET) for best results
- Check `output/` folder for CSV results
- Customize the stock lists in `signals/small_cap.py` and `signals/earnings_volatility.py`
- Adjust scan frequency in `scheduler.py` if needed
