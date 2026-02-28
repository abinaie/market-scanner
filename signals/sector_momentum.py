"""Sector momentum rotation signal."""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta


SECTOR_ETFS = {
    'XLK': 'Technology',
    'XLF': 'Financials',
    'XLE': 'Energy',
    'XLV': 'Health Care',
    'XLY': 'Consumer Discretionary',
    'XLP': 'Consumer Staples',
    'XLI': 'Industrials',
    'XLB': 'Materials',
    'XLRE': 'Real Estate',
    'XLU': 'Utilities',
    'XLC': 'Communication Services'
}


def calculate_sector_momentum():
    """
    Calculate 1-month and 3-month returns for sector ETFs.
    Returns top 2 (bullish) and bottom 2 (bearish) sectors.
    """
    end_date = datetime.now()
    start_date = end_date - timedelta(days=100)

    results = []

    for ticker, sector_name in SECTOR_ETFS.items():
        try:
            etf = yf.Ticker(ticker)
            hist = etf.history(start=start_date, end=end_date)

            if len(hist) < 60:
                print(f"Warning: Insufficient data for {ticker}")
                continue

            current_price = hist['Close'].iloc[-1]
            price_1m_ago = hist['Close'].iloc[-21] if len(hist) >= 21 else hist['Close'].iloc[0]
            price_3m_ago = hist['Close'].iloc[-63] if len(hist) >= 63 else hist['Close'].iloc[0]

            return_1m = ((current_price - price_1m_ago) / price_1m_ago) * 100
            return_3m = ((current_price - price_3m_ago) / price_3m_ago) * 100

            momentum_score = (return_1m * 0.6) + (return_3m * 0.4)

            results.append({
                'ticker': ticker,
                'sector': sector_name,
                'return_1m': return_1m,
                'return_3m': return_3m,
                'momentum_score': momentum_score
            })

        except Exception as e:
            print(f"Error fetching data for {ticker}: {e}")
            continue

    if not results:
        return []

    df = pd.DataFrame(results)
    df = df.sort_values('momentum_score', ascending=False)

    opportunities = []

    if len(df) >= 2:
        for _, row in df.head(2).iterrows():
            opportunities.append({
                'ticker': row['ticker'],
                'signal': 'Sector Momentum (Bullish)',
                'direction': 'Buy',
                'details': f"{row['sector']}: 1M={row['return_1m']:.2f}%, 3M={row['return_3m']:.2f}%"
            })

    if len(df) >= 2:
        for _, row in df.tail(2).iterrows():
            opportunities.append({
                'ticker': row['ticker'],
                'signal': 'Sector Momentum (Bearish)',
                'direction': 'Sell',
                'details': f"{row['sector']}: 1M={row['return_1m']:.2f}%, 3M={row['return_3m']:.2f}%"
            })

    return opportunities


if __name__ == '__main__':
    print("Testing Sector Momentum Signal...")
    opps = calculate_sector_momentum()
    for opp in opps:
        print(f"{opp['ticker']} - {opp['signal']} - {opp['direction']}")
        print(f"  {opp['details']}")
