"""Background scheduler for automated market scanning."""
import os
from datetime import datetime
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz
from dotenv import load_dotenv

from scan import run_scan
from alerts.desktop import send_desktop_alert
from alerts.email_alert import send_email_alert


load_dotenv()


class MarketScanner:
    """Automated market scanner with alerts."""

    def __init__(self):
        self.timezone = pytz.timezone(os.getenv('TIMEZONE', 'America/New_York'))
        self.previous_opportunities = set()

    def is_market_hours(self):
        """Check if current time is within market hours."""
        now = datetime.now(self.timezone)

        if now.weekday() >= 5:
            return False

        market_open = now.replace(hour=9, minute=30, second=0, microsecond=0)
        market_close = now.replace(hour=16, minute=0, second=0, microsecond=0)

        return market_open <= now <= market_close

    def scan_and_alert(self):
        """Run scan and send alerts for new opportunities."""
        if not self.is_market_hours():
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Outside market hours. Skipping scan.")
            return

        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Running scheduled scan...")

        try:
            opportunities = run_scan()

            if not opportunities:
                print("No opportunities found in this scan.")
                return

            new_opportunities = []
            current_tickers = set()

            for opp in opportunities:
                ticker_key = f"{opp['ticker']}_{opp['direction']}"
                current_tickers.add(ticker_key)

                if ticker_key not in self.previous_opportunities:
                    new_opportunities.append(opp)

            self.previous_opportunities = current_tickers

            if not new_opportunities:
                print(f"No new opportunities. All {len(opportunities)} are repeats.")
                return

            print(f"\n{len(new_opportunities)} new opportunities detected!")

            for opp in new_opportunities:
                send_desktop_alert(
                    ticker=opp['ticker'],
                    direction=opp['direction'],
                    confidence=opp['confidence']
                )

            high_confidence = [opp for opp in new_opportunities if opp['confidence'] >= 2]

            if high_confidence:
                print(f"\nSending email alert for {len(high_confidence)} high-confidence opportunities...")
                send_email_alert(high_confidence)

        except Exception as e:
            print(f"Error during scheduled scan: {e}")
            import traceback
            traceback.print_exc()

    def start(self):
        """Start the background scheduler."""
        scheduler = BlockingScheduler(timezone=self.timezone)

        scheduler.add_job(
            self.scan_and_alert,
            trigger=CronTrigger(
                day_of_week='mon-fri',
                hour='9-16',
                minute='*/30',
                timezone=self.timezone
            ),
            id='market_scan',
            name='Market Scanner',
            max_instances=1
        )

        print("=== Market Scanner Scheduler ===")
        print(f"Timezone: {self.timezone}")
        print(f"Schedule: Every 30 minutes, Mon-Fri, 9:30 AM - 4:00 PM ET")
        print(f"Started at: {datetime.now(self.timezone).strftime('%Y-%m-%d %H:%M:%S %Z')}")
        print("\nPress Ctrl+C to stop.\n")

        try:
            scheduler.start()
        except KeyboardInterrupt:
            print("\n\nScheduler stopped by user.")
            scheduler.shutdown()


if __name__ == '__main__':
    scanner = MarketScanner()
    scanner.start()
