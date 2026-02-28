"""Short-dated options activity signal."""
import os
import requests
from datetime import datetime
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


def get_stock_quote(ticker):
    """Get current stock price from Tradier."""
    try:
        api_url = os.getenv('TRADIER_API_URL', 'https://api.tradier.com/v1')
        headers = get_tradier_headers()

        quote_url = f"{api_url}/markets/quotes"
        params = {'symbols': ticker}

        resp = requests.get(quote_url, headers=headers, params=params, timeout=10)

        if resp.status_code != 200:
            return None

        data = resp.json()
        if 'quotes' not in data or 'quote' not in data['quotes']:
            return None

        quote = data['quotes']['quote']
        return quote.get('last') or quote.get('close')

    except Exception as e:
        print(f"Error fetching quote for {ticker}: {e}")
        return None


def analyze_options_chain(ticker, direction_hint=None):
    """
    Pull nearest weekly options chain for ticker.
    Identify unusual activity: volume > open interest.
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

        current_price = get_stock_quote(ticker)
        if not current_price:
            return None

        unusual_options = []

        for opt in options:
            if not isinstance(opt, dict):
                continue

            volume = opt.get('volume', 0) or 0
            open_interest = opt.get('open_interest', 0) or 0
            strike = opt.get('strike', 0)
            option_type = opt.get('option_type', '')

            if volume > open_interest and volume > 100 and open_interest > 0:
                unusual_options.append({
                    'strike': strike,
                    'type': option_type,
                    'volume': volume,
                    'open_interest': open_interest,
                    'expiry': nearest_expiry
                })

        if not unusual_options:
            return None

        unusual_options.sort(key=lambda x: x['volume'], reverse=True)

        best_option = unusual_options[0]

        if direction_hint == 'Buy':
            option_direction = 'Call'
            relevant = [o for o in unusual_options if o['type'] == 'call']
        elif direction_hint == 'Sell':
            option_direction = 'Put'
            relevant = [o for o in unusual_options if o['type'] == 'put']
        else:
            relevant = unusual_options
            option_direction = 'Call' if best_option['type'] == 'call' else 'Put'

        if relevant:
            best_option = relevant[0]

        return {
            'ticker': ticker,
            'current_price': current_price,
            'strike': best_option['strike'],
            'expiry': best_option['expiry'],
            'type': option_direction,
            'volume': best_option['volume'],
            'open_interest': best_option['open_interest']
        }

    except Exception as e:
        print(f"Error analyzing options for {ticker}: {e}")
        return None


if __name__ == '__main__':
    print("Testing Options Activity Signal...")
    test_ticker = 'AAPL'
    result = analyze_options_chain(test_ticker)
    if result:
        print(f"{result['ticker']} - {result['type']} ${result['strike']} exp {result['expiry']}")
        print(f"  Vol: {result['volume']} | OI: {result['open_interest']}")
    else:
        print(f"No unusual activity found for {test_ticker}")
