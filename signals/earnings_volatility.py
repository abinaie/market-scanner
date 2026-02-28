"""Earnings volatility signal."""
import os
import requests
import yfinance as yf
from datetime import datetime, timedelta
from dotenv import load_dotenv


load_dotenv()


def get_tradier_headers():
    """Get headers for Tradier API requests."""
    api_key = os.getenv('TRADIER_API_KEY')
    if not api_key:
        raise ValueError("TRADIER_API_KEY not found in environment variables")
    return {
        'Authorization': f'Bearer {api_key}',
        'Accept': 'application/json'
    }


def get_upcoming_earnings_stocks():
    """
    Get stocks with earnings in next 5 days using yfinance.
    Returns a sample set of commonly-traded stocks.
    """
    popular_stocks = [
        'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'TSLA', 'META', 'BRK.B',
        'V', 'JNJ', 'WMT', 'JPM', 'PG', 'MA', 'UNH', 'HD', 'DIS', 'PYPL',
        'NFLX', 'ADBE', 'NKE', 'CRM', 'INTC', 'CSCO', 'PFE', 'ABT', 'TMO',
        'COST', 'AVGO', 'MRK', 'ORCL', 'AMD', 'QCOM', 'TXN', 'INTU', 'SBUX',
        'BKNG', 'GILD', 'MDLZ', 'AMAT', 'ADP', 'ISRG', 'REGN', 'VRTX', 'MU'
    ]

    upcoming = []
    today = datetime.now()
    target_date = today + timedelta(days=5)

    for ticker in popular_stocks:
        try:
            stock = yf.Ticker(ticker)
            calendar = stock.calendar

            if calendar is not None and 'Earnings Date' in calendar.index:
                earnings_date = calendar.loc['Earnings Date'].iloc[0]

                if pd.notna(earnings_date):
                    if isinstance(earnings_date, str):
                        earnings_date = pd.to_datetime(earnings_date)

                    if today <= earnings_date <= target_date:
                        upcoming.append(ticker)
        except Exception:
            continue

    return upcoming


def get_iv_from_tradier(ticker):
    """
    Get implied volatility for nearest expiry options from Tradier.
    """
    try:
        api_url = os.getenv('TRADIER_API_URL', 'https://api.tradier.com/v1')
        headers = get_tradier_headers()

        expirations_url = f"{api_url}/markets/options/expirations"
        params = {'symbol': ticker}

        resp = requests.get(expirations_url, headers=headers, params=params, timeout=10)

        if resp.status_code != 200:
            return None

        data = resp.json()
        if 'expirations' not in data or 'date' not in data['expirations']:
            return None

        expirations = data['expirations']['date']
        if not expirations or len(expirations) == 0:
            return None

        nearest_expiry = expirations[0] if isinstance(expirations, list) else expirations

        chain_url = f"{api_url}/markets/options/chains"
        chain_params = {'symbol': ticker, 'expiration': nearest_expiry}

        chain_resp = requests.get(chain_url, headers=headers, params=chain_params, timeout=10)

        if chain_resp.status_code != 200:
            return None

        chain_data = chain_resp.json()
        if 'options' not in chain_data or 'option' not in chain_data['options']:
            return None

        options = chain_data['options']['option']
        if not options:
            return None

        ivs = [opt.get('greeks', {}).get('mid_iv', 0) for opt in options if isinstance(opt, dict)]
        ivs = [iv for iv in ivs if iv and iv > 0]

        if ivs:
            avg_iv = sum(ivs) / len(ivs)
            return avg_iv

        return None

    except Exception as e:
        print(f"Error fetching IV for {ticker}: {e}")
        return None


def calculate_earnings_volatility():
    """
    Identify stocks with upcoming earnings and elevated IV.
    """
    import pandas as pd

    earnings_stocks = get_upcoming_earnings_stocks()

    if not earnings_stocks:
        return []

    opportunities = []

    for ticker in earnings_stocks:
        try:
            iv = get_iv_from_tradier(ticker)

            if iv is None:
                continue

            iv_pct = iv * 100

            if iv_pct > 50:
                opportunities.append({
                    'ticker': ticker,
                    'signal': 'Earnings Volatility',
                    'direction': 'Neutral',
                    'details': f"Earnings within 5 days | IV: {iv_pct:.1f}%"
                })

        except Exception as e:
            print(f"Error processing {ticker}: {e}")
            continue

    return opportunities


if __name__ == '__main__':
    print("Testing Earnings Volatility Signal...")
    opps = calculate_earnings_volatility()
    for opp in opps:
        print(f"{opp['ticker']} - {opp['signal']} - {opp['direction']}")
        print(f"  {opp['details']}")
