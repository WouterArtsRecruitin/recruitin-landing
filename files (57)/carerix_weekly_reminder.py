#!/usr/bin/env python3
"""
Carerix Weekly Reminder Automation
===================================
Sends personalized weekly reminders to recruiters with Carerix metrics.

Features:
- Reads data from Google Sheets
- Sends branded HTML emails via Gmail
- Logs sent emails back to Sheet
- Rotating weekly tips
- Error handling and logging

Setup Requirements:
1. Google Cloud Project with Sheets + Gmail API enabled
2. Service account credentials (JSON file)
3. Google Sheet with recruiter data
4. Email template HTML file

Usage:
    python carerix_weekly_reminder.py --test  # Dry run (no emails)
    python carerix_weekly_reminder.py         # Send real emails
"""

import os
import sys
import argparse
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import json

# Google API imports
try:
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    import base64
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
except ImportError:
    print("ERROR: Missing required packages. Install with:")
    print("pip install --upgrade google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client")
    sys.exit(1)

# Configuration
CONFIG = {
    'SHEET_ID': 'YOUR_GOOGLE_SHEET_ID',  # Replace with actual Sheet ID
    'SHEET_NAME': 'Sheet1',
    'FROM_EMAIL': 'artsrecruitin@gmail.com',
    'TEMPLATE_PATH': './recruitin_branded_email.html',
    'CREDENTIALS_PATH': './credentials.json',  # Service account JSON
    'LOG_FILE': './carerix_reminder.log',
    'SCOPES': [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/gmail.send'
    ]
}

# Weekly rotating tips (data-driven)
WEEKLY_TIPS = [
    "Stuur een kort bericht naar kandidaten die je al >7 dagen niet hebt gesproken - houdt ze warm en toont betrokkenheid.",
    "Block maandagochtend 1 uur voor alle Carerix updates. Batch processing bespaart 40% tijd vs. doorlopend updaten.",
    "Matches in 'Gesprekken' >7 dagen = grootste bottleneck (94% van time-to-hire). Log feedback direct na elk gesprek.",
    "80% van matches blijft in 'Nieuw' stage hangen. Move naar Selectie binnen 2 dagen = +35% conversion naar hire.",
    "Candidates van eigen website converteren 2x beter dan job boards. Investeer in SEO en bedrijfspagina optimalisatie.",
    "Gemiddelde time-to-hire is 15.69 dagen. Elke dag sneller = €150 besparing per placement (opportunity cost).",
]

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(CONFIG['LOG_FILE']),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class CarerixReminderBot:
    """Main bot class for sending Carerix weekly reminders."""
    
    def __init__(self, test_mode: bool = False):
        """Initialize the bot with Google API credentials."""
        self.test_mode = test_mode
        self.credentials = None
        self.sheets_service = None
        self.gmail_service = None
        
        logger.info(f"Initializing CarerixReminderBot (test_mode={test_mode})")
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google APIs."""
        try:
            self.credentials = service_account.Credentials.from_service_account_file(
                CONFIG['CREDENTIALS_PATH'],
                scopes=CONFIG['SCOPES']
            )
            
            # Build service clients
            self.sheets_service = build('sheets', 'v4', credentials=self.credentials)
            self.gmail_service = build('gmail', 'v1', credentials=self.credentials)
            
            logger.info("Successfully authenticated with Google APIs")
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            raise
    
    def get_recruiters_from_sheet(self) -> List[Dict]:
        """
        Fetch recruiter data from Google Sheet.
        
        Returns:
            List of dicts with recruiter data
        """
        try:
            result = self.sheets_service.spreadsheets().values().get(
                spreadsheetId=CONFIG['SHEET_ID'],
                range=f"{CONFIG['SHEET_NAME']}!A2:Z"  # Skip header row
            ).execute()
            
            values = result.get('values', [])
            
            if not values:
                logger.warning("No data found in Google Sheet")
                return []
            
            # Parse rows into dict (assuming column order from our template)
            recruiters = []
            for row in values:
                if len(row) < 3:  # Need at least name, email, status
                    continue
                
                # Only process active recruiters
                if len(row) > 24 and row[24].lower() != 'active':
                    continue
                
                recruiter = {
                    'name': row[0] if len(row) > 0 else '',
                    'email': row[1] if len(row) > 1 else '',
                    'bureau': row[2] if len(row) > 2 else '',
                    'week': row[3] if len(row) > 3 else '',
                    'nieuwe_kandidaten': row[4] if len(row) > 4 else '0',
                    'matches_gemaakt': row[5] if len(row) > 5 else '0',
                    'matches_hired': row[6] if len(row) > 6 else '0',
                    'matches_rejected': row[7] if len(row) > 7 else '0',
                    'success_ratio': row[8] if len(row) > 8 else '0',
                    'time_to_hire': row[9] if len(row) > 9 else '0',
                    'time_to_reject': row[10] if len(row) > 10 else '0',
                    'kandidaten_stale': row[11] if len(row) > 11 else '0',
                    'matches_nieuw_stale': row[12] if len(row) > 12 else '0',
                    'matches_gesprekken_stale': row[13] if len(row) > 13 else '0',
                    'matches_zonder_voorstel': row[14] if len(row) > 14 else '0',
                    'interviews_feedback_open': row[15] if len(row) > 15 else '0',
                    'website_kandidaten': row[16] if len(row) > 16 else '0',
                    'online_applicaties': row[17] if len(row) > 17 else '0',
                    'direct_toegevoegd': row[18] if len(row) > 18 else '0',
                    'actieve_vacatures': row[19] if len(row) > 19 else '0',
                    'placements': row[6] if len(row) > 6 else '0',  # Same as hired
                    'row_number': len(recruiters) + 2  # Track row for updates
                }
                
                recruiters.append(recruiter)
            
            logger.info(f"Loaded {len(recruiters)} active recruiters from Sheet")
            return recruiters
            
        except HttpError as e:
            logger.error(f"Failed to read Google Sheet: {e}")
            raise
    
    def load_email_template(self) -> str:
        """Load HTML email template from file."""
        try:
            with open(CONFIG['TEMPLATE_PATH'], 'r', encoding='utf-8') as f:
                template = f.read()
            logger.info("Loaded email template")
            return template
        except Exception as e:
            logger.error(f"Failed to load email template: {e}")
            raise
    
    def personalize_email(self, template: str, recruiter: Dict) -> str:
        """
        Replace template variables with recruiter data.
        
        Args:
            template: HTML template string
            recruiter: Dict with recruiter data
            
        Returns:
            Personalized HTML string
        """
        # Get current week number
        week_num = datetime.now().isocalendar()[1]
        datum = datetime.now().strftime('%d %b %Y')
        
        # Get weekly tip (rotate based on week number)
        tip = WEEKLY_TIPS[week_num % len(WEEKLY_TIPS)]
        
        # Calculate percentages for source breakdown
        total_candidates = (
            int(recruiter['website_kandidaten']) +
            int(recruiter['online_applicaties']) +
            int(recruiter['direct_toegevoegd'])
        )
        
        if total_candidates > 0:
            website_pct = int((int(recruiter['website_kandidaten']) / total_candidates) * 100)
            online_pct = int((int(recruiter['online_applicaties']) / total_candidates) * 100)
            direct_pct = int((int(recruiter['direct_toegevoegd']) / total_candidates) * 100)
        else:
            website_pct = online_pct = direct_pct = 33
        
        # Replacements map
        replacements = {
            '{{RecruiterName}}': recruiter['name'],
            '{{WeekNummer}}': str(week_num),
            '{{Datum}}': datum,
            '{{NieuweKandidaten}}': recruiter['nieuwe_kandidaten'],
            '{{MatchesGemaakt}}': recruiter['matches_gemaakt'],
            '{{Placements}}': recruiter['placements'],
            '{{KandidatenStale}}': recruiter['kandidaten_stale'],
            '{{MatchesNieuwStale}}': recruiter['matches_nieuw_stale'],
            '{{MatchesGesprekkenStale}}': recruiter['matches_gesprekken_stale'],
            '{{MatchesZonderVoorstel}}': recruiter['matches_zonder_voorstel'],
            '{{TipVanDeWeek}}': tip,
            '{{WebsiteKandidaten}}': recruiter['website_kandidaten'],
            '{{OnlineApplicaties}}': recruiter['online_applicaties'],
            '{{DirectToegevoegd}}': recruiter['direct_toegevoegd'],
            '{{WebsitePercent}}': str(website_pct),
            '{{OnlinePercent}}': str(online_pct),
            '{{DirectPercent}}': str(direct_pct),
            '{{CarerixLinkKandidatenStale}}': 'https://carerix.app/kandidaten?filter=stale',
            '{{CarerixLinkNieuwStale}}': 'https://carerix.app/matches?status=nieuw&days=>3',
            '{{CarerixLinkGesprekkenStale}}': 'https://carerix.app/matches?status=gesprekken&days=>7',
            '{{FeedbackLink}}': 'mailto:artsrecruitin@gmail.com?subject=Feedback%20Weekly%20Reminder',
        }
        
        # Apply replacements
        personalized = template
        for key, value in replacements.items():
            personalized = personalized.replace(key, str(value))
        
        return personalized
    
    def send_email(self, to_email: str, subject: str, html_body: str) -> bool:
        """
        Send email via Gmail API.
        
        Args:
            to_email: Recipient email
            subject: Email subject
            html_body: HTML email body
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            message = MIMEMultipart('alternative')
            message['to'] = to_email
            message['from'] = CONFIG['FROM_EMAIL']
            message['subject'] = subject
            
            # Attach HTML body
            html_part = MIMEText(html_body, 'html', 'utf-8')
            message.attach(html_part)
            
            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
            
            if self.test_mode:
                logger.info(f"[TEST MODE] Would send email to {to_email}")
                return True
            
            # Send message
            self.gmail_service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()
            
            logger.info(f"✓ Sent email to {to_email}")
            return True
            
        except HttpError as e:
            logger.error(f"✗ Failed to send email to {to_email}: {e}")
            return False
    
    def update_sheet_sent_status(self, recruiter: Dict):
        """Update Google Sheet with sent timestamp."""
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            row_num = recruiter['row_number']
            
            # Update "Last Sent" column (column Z = 26)
            self.sheets_service.spreadsheets().values().update(
                spreadsheetId=CONFIG['SHEET_ID'],
                range=f"{CONFIG['SHEET_NAME']}!Z{row_num}",
                valueInputOption='RAW',
                body={'values': [[timestamp]]}
            ).execute()
            
            logger.info(f"Updated Sheet row {row_num} with sent timestamp")
            
        except HttpError as e:
            logger.error(f"Failed to update Sheet: {e}")
    
    def run(self):
        """Main execution flow."""
        logger.info("=" * 60)
        logger.info("Starting Carerix Weekly Reminder Bot")
        logger.info(f"Timestamp: {datetime.now()}")
        logger.info(f"Test Mode: {self.test_mode}")
        logger.info("=" * 60)
        
        try:
            # Load recruiters from Sheet
            recruiters = self.get_recruiters_from_sheet()
            
            if not recruiters:
                logger.warning("No active recruiters found. Exiting.")
                return
            
            # Load email template
            template = self.load_email_template()
            
            # Send emails
            sent_count = 0
            failed_count = 0
            
            for recruiter in recruiters:
                try:
                    # Personalize email
                    html_body = self.personalize_email(template, recruiter)
                    
                    # Send email
                    subject = f"🗓️ Vrijdag Check: Update je Carerix pipeline"
                    success = self.send_email(
                        recruiter['email'],
                        subject,
                        html_body
                    )
                    
                    if success:
                        sent_count += 1
                        # Update Sheet with sent status
                        if not self.test_mode:
                            self.update_sheet_sent_status(recruiter)
                    else:
                        failed_count += 1
                    
                except Exception as e:
                    logger.error(f"Error processing {recruiter['name']}: {e}")
                    failed_count += 1
            
            # Summary
            logger.info("=" * 60)
            logger.info("SUMMARY")
            logger.info(f"Total recruiters: {len(recruiters)}")
            logger.info(f"✓ Sent successfully: {sent_count}")
            logger.info(f"✗ Failed: {failed_count}")
            logger.info("=" * 60)
            
        except Exception as e:
            logger.error(f"Fatal error in main execution: {e}")
            raise


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Carerix Weekly Reminder Automation'
    )
    parser.add_argument(
        '--test',
        action='store_true',
        help='Run in test mode (no emails sent)'
    )
    parser.add_argument(
        '--recruiter',
        type=str,
        help='Send to specific recruiter email only (for testing)'
    )
    
    args = parser.parse_args()
    
    try:
        bot = CarerixReminderBot(test_mode=args.test)
        bot.run()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
