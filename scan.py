"""Main market scanner CLI tool."""
import os
import pandas as pd
from datetime import datetime
from tabulate import tabulate
from dotenv import load_dotenv

from signals.sector_momentum import calculate_sector_momentum
from signals.small_cap import calculate_small_cap_momentum
from signals.earnings_volatility import calculate_earnings_volatility
from signals.options_activity import analyze_options_chain


load_dotenv()


def merge_opportunities(sector_opps, smallcap_opps, earnings_opps):
    """
    Merge all signal opportunities and calculate confidence scores.
    Enrich with options data where applicable.
    """
    ticker_signals = {}

    for opp in sector_opps:
        ticker = opp['ticker']
        if ticker not in ticker_signals:
            ticker_signals[ticker] = {
                'ticker': ticker,
                'signals': [],
                'direction': opp['direction'],
                'details': []
            }
        ticker_signals[ticker]['signals'].append(opp['signal'])
        ticker_signals[ticker]['details'].append(opp['details'])

    for opp in smallcap_opps:
        ticker = opp['ticker']
        if ticker not in ticker_signals:
            ticker_signals[ticker] = {
                'ticker': ticker,
                'signals': [],
                'direction': opp['direction'],
                'details': []
            }
        ticker_signals[ticker]['signals'].append(opp['signal'])
        ticker_signals[ticker]['details'].append(opp['details'])

    for opp in earnings_opps:
        ticker = opp['ticker']
        if ticker not in ticker_signals:
            ticker_signals[ticker] = {
                'ticker': ticker,
                'signals': [],
                'direction': 'Neutral',
                'details': []
            }
        ticker_signals[ticker]['signals'].append(opp['signal'])
        ticker_signals[ticker]['details'].append(opp['details'])

    opportunities = []

    for ticker, data in ticker_signals.items():
        num_signals = len(data['signals'])
        confidence = min(num_signals, 3)

        options_data = analyze_options_chain(ticker, data['direction'])

        opportunity = {
            'ticker': ticker,
            'signals_triggered': ', '.join(data['signals']),
            'direction': data['direction'],
            'confidence': confidence,
            'current_price': options_data['current_price'] if options_data else None,
            'option_type': options_data['type'] if options_data else None,
            'option_strike': options_data['strike'] if options_data else None,
            'option_expiry': options_data['expiry'] if options_data else None,
            'iv': None,
            'details': ' | '.join(data['details'])
        }

        opportunities.append(opportunity)

    return opportunities


def format_results_table(opportunities):
    """Format opportunities as a readable table."""
    if not opportunities:
        return "No opportunities found."

    table_data = []

    for opp in opportunities:
        stars = '⭐' * opp['confidence']

        option_str = ''
        if opp['option_strike'] and opp['option_type']:
            option_str = f"{opp['option_type']} ${opp['option_strike']:.0f}"
            if opp['option_expiry']:
                option_str += f" ({opp['option_expiry']})"

        price_str = f"${opp['current_price']:.2f}" if opp['current_price'] else 'N/A'

        table_data.append([
            opp['ticker'],
            opp['signals_triggered'],
            opp['direction'],
            option_str or 'N/A',
            price_str,
            stars
        ])

    headers = ['Ticker', 'Signals', 'Direction', 'Suggested Option', 'Current Price', 'Confidence']
    return tabulate(table_data, headers=headers, tablefmt='grid')


def save_to_csv(opportunities):
    """Save opportunities to timestamped CSV file."""
    if not opportunities:
        print("No opportunities to save.")
        return None

    os.makedirs('output', exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"output/scan_{timestamp}.csv"

    df = pd.DataFrame(opportunities)
    df.to_csv(filename, index=False)

    print(f"\nResults saved to: {filename}")
    return filename


def run_scan():
    """Execute full market scan."""
    print("=== Market Scanner ===")
    print(f"Scan started at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    print("Running Sector Momentum scan...")
    sector_opps = calculate_sector_momentum()
    print(f"Found {len(sector_opps)} sector opportunities\n")

    print("Running Small-Cap Momentum scan...")
    smallcap_opps = calculate_small_cap_momentum()
    print(f"Found {len(smallcap_opps)} small-cap opportunities\n")

    print("Running Earnings Volatility scan...")
    earnings_opps = calculate_earnings_volatility()
    print(f"Found {len(earnings_opps)} earnings opportunities\n")

    print("Merging signals and enriching with options data...")
    opportunities = merge_opportunities(sector_opps, smallcap_opps, earnings_opps)

    opportunities.sort(key=lambda x: x['confidence'], reverse=True)

    print("\n" + "="*80)
    print("RESULTS")
    print("="*80 + "\n")

    print(format_results_table(opportunities))

    save_to_csv(opportunities)

    print(f"\nScan completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Total opportunities: {len(opportunities)}")

    return opportunities


if __name__ == '__main__':
    try:
        run_scan()
    except KeyboardInterrupt:
        print("\nScan interrupted by user.")
    except Exception as e:
        print(f"\nError during scan: {e}")
        import traceback
        traceback.print_exc()
