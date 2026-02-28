"""Desktop notification alerts."""
from plyer import notification


def send_desktop_alert(ticker, direction, confidence):
    """
    Send a desktop push notification on macOS.

    Args:
        ticker: Stock symbol
        direction: Buy/Sell
        confidence: Number of stars (1-3)
    """
    try:
        stars = '⭐' * confidence
        title = f"Trading Alert: {ticker}"
        message = f"{direction} signal detected\nConfidence: {stars}"

        notification.notify(
            title=title,
            message=message,
            app_name='Market Scanner',
            timeout=10
        )

        return True

    except Exception as e:
        print(f"Error sending desktop notification: {e}")
        return False


if __name__ == '__main__':
    print("Testing desktop notification...")
    send_desktop_alert('AAPL', 'Buy', 3)
    print("Notification sent!")
