"""Small-cap momentum signal."""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta


def get_iwm_holdings():
    """
    Get a sample list of Russell 2000 components.
    In production, you could fetch actual IWM holdings or use a comprehensive list.
    For now, using a curated list of liquid small-caps.
    """
    return [
        'AAON', 'ACIW', 'ACLS', 'ADMA', 'AEIS', 'AGYS', 'ALKT', 'AMED', 'AMWD',
        'APAM', 'AROC', 'ATEX', 'ATKR', 'BANR', 'BCPC', 'BELFB', 'BMRC', 'BNL',
        'BOOT', 'BRC', 'CALX', 'CATY', 'CBRL', 'CEIX', 'CENTA', 'CHCO', 'CIR',
        'COLB', 'COOP', 'CPK', 'CRMT', 'CRVL', 'CSWI', 'CVBF', 'CZFS', 'DAN',
        'DIOD', 'DNOW', 'DOOR', 'DORM', 'ENS', 'ENSG', 'ESE', 'EWBC', 'FELE',
        'FFIN', 'FHB', 'FIBK', 'FULT', 'GFF', 'GKOS', 'GTLS', 'GVA', 'HCC',
        'HCCI', 'IIPR', 'IPAR', 'ITGR', 'KAI', 'KFY', 'LBRT', 'LCII', 'MATX',
        'MCY', 'MGRC', 'MLI', 'MRTN', 'MTDR', 'MTX', 'NAVI', 'NEO', 'NOG',
        'NPO', 'NSIT', 'OGS', 'ONB', 'PATK', 'PECO', 'PFSI', 'PLAB', 'PNFP',
        'POR', 'POWL', 'PPBI', 'PRG', 'PRIM', 'PTEN', 'PUMP', 'RBBN', 'ROCK',
        'RUSHA', 'SANM', 'SBH', 'SFNC', 'SIG', 'SXI', 'TDS', 'TGNA', 'THRM',
        'TKR', 'TRNO', 'TTMI', 'UNF', 'UPBD', 'VMEO', 'WD', 'WTFC', 'WWD', 'YETI'
    ]


def calculate_small_cap_momentum(max_candidates=15):
    """
    Screen small-cap stocks for momentum breakouts.
    Criteria: 20-day high with above-average volume.
    """
    tickers = get_iwm_holdings()
    end_date = datetime.now()
    start_date = end_date - timedelta(days=40)

    opportunities = []

    for ticker in tickers:
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(start=start_date, end=end_date)

            if len(hist) < 20:
                continue

            current_price = hist['Close'].iloc[-1]
            high_20d = hist['Close'].iloc[-20:].max()
            avg_volume_20d = hist['Volume'].iloc[-20:].mean()
            recent_volume = hist['Volume'].iloc[-1]

            if current_price >= high_20d * 0.99 and recent_volume > avg_volume_20d * 1.2:
                opportunities.append({
                    'ticker': ticker,
                    'signal': 'Small-Cap Momentum',
                    'direction': 'Buy',
                    'details': f"20D High Breakout | Vol: {recent_volume / avg_volume_20d:.1f}x avg"
                })

                if len(opportunities) >= max_candidates:
                    break

        except Exception as e:
            continue

    return opportunities


if __name__ == '__main__':
    print("Testing Small-Cap Momentum Signal...")
    opps = calculate_small_cap_momentum()
    for opp in opps:
        print(f"{opp['ticker']} - {opp['signal']} - {opp['direction']}")
        print(f"  {opp['details']}")
