"""Email alert system."""
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from dotenv import load_dotenv


load_dotenv()


def send_email_alert(opportunities):
    """
    Send email alert for high-confidence opportunities (2+ stars).

    Args:
        opportunities: List of opportunity dicts with ticker, direction, confidence, etc.
    """
    smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    smtp_port = int(os.getenv('SMTP_PORT', '587'))
    smtp_username = os.getenv('SMTP_USERNAME')
    smtp_password = os.getenv('SMTP_PASSWORD')
    alert_email_to = os.getenv('ALERT_EMAIL_TO')

    if not all([smtp_username, smtp_password, alert_email_to]):
        print("Email configuration incomplete. Skipping email alert.")
        return False

    high_confidence = [opp for opp in opportunities if opp.get('confidence', 1) >= 2]

    if not high_confidence:
        return False

    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"Market Scanner Alert - {len(high_confidence)} High-Confidence Opportunities"
        msg['From'] = smtp_username
        msg['To'] = alert_email_to

        body = f"Market Scanner Alert\n"
        body += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        body += f"High-confidence opportunities detected ({len(high_confidence)}):\n\n"

        for opp in high_confidence:
            stars = '⭐' * opp.get('confidence', 1)
            body += f"{opp['ticker']} - {opp['direction']} {stars}\n"
            body += f"  Signals: {opp.get('signals_triggered', 'N/A')}\n"

            if opp.get('option_strike'):
                body += f"  Suggested: {opp.get('option_type', '')} ${opp['option_strike']} exp {opp.get('option_expiry', '')}\n"

            if opp.get('current_price'):
                body += f"  Current Price: ${opp['current_price']:.2f}\n"

            if opp.get('iv'):
                body += f"  IV: {opp['iv']:.1f}%\n"

            body += "\n"

        body += "\nThis is an automated alert from Market Scanner.\n"

        text_part = MIMEText(body, 'plain')
        msg.attach(text_part)

        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(smtp_username, smtp_password)
            server.send_message(msg)

        print(f"Email alert sent to {alert_email_to}")
        return True

    except Exception as e:
        print(f"Error sending email alert: {e}")
        return False


if __name__ == '__main__':
    test_opps = [
        {
            'ticker': 'AAPL',
            'direction': 'Buy',
            'confidence': 3,
            'signals_triggered': 'Sector Momentum, Small-Cap Momentum',
            'option_strike': 175,
            'option_type': 'Call',
            'option_expiry': '2024-03-15',
            'current_price': 172.50,
            'iv': 28.5
        }
    ]

    print("Testing email alert...")
    send_email_alert(test_opps)
