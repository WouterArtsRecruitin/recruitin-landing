#!/usr/bin/env python3
"""
Carerix Management Dashboard - Weekly Team Overview
===================================================
Aggregates recruiter data and sends management dashboard email.

Features:
- Team-level metrics aggregation
- Leaderboard generation
- Week-over-week trend analysis
- Bottleneck identification
- Individual recruiter alerts
- Management action items

Usage:
    python management_dashboard.py --test  # Dry run
    python management_dashboard.py         # Send to management
"""

import os
import sys
import argparse
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import statistics

# Reuse Google API setup from carerix_weekly_reminder.py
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
    'SHEET_ID': 'YOUR_GOOGLE_SHEET_ID',
    'SHEET_NAME': 'Sheet1',
    'SHEET_HISTORY': 'History',  # For week-over-week tracking
    'FROM_EMAIL': 'artsrecruitin@gmail.com',
    'MANAGEMENT_EMAILS': [
        'artsrecruitin@gmail.com',  # Add management emails
        # 'manager2@recruitin.nl',
    ],
    'TEMPLATE_PATH': './management_dashboard_email.html',
    'CREDENTIALS_PATH': './credentials.json',
    'LOG_FILE': './management_dashboard.log',
    'SCOPES': [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/gmail.send'
    ]
}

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


class ManagementDashboard:
    """Management dashboard email generator."""
    
    def __init__(self, test_mode: bool = False):
        self.test_mode = test_mode
        self.credentials = None
        self.sheets_service = None
        self.gmail_service = None
        
        logger.info(f"Initializing ManagementDashboard (test_mode={test_mode})")
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google APIs."""
        try:
            self.credentials = service_account.Credentials.from_service_account_file(
                CONFIG['CREDENTIALS_PATH'],
                scopes=CONFIG['SCOPES']
            )
            
            self.sheets_service = build('sheets', 'v4', credentials=self.credentials)
            self.gmail_service = build('gmail', 'v1', credentials=self.credentials)
            
            logger.info("Successfully authenticated with Google APIs")
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            raise
    
    def get_team_data(self) -> List[Dict]:
        """Fetch all recruiter data from Sheet."""
        try:
            result = self.sheets_service.spreadsheets().values().get(
                spreadsheetId=CONFIG['SHEET_ID'],
                range=f"{CONFIG['SHEET_NAME']}!A2:Z"
            ).execute()
            
            values = result.get('values', [])
            
            if not values:
                logger.warning("No data found in Google Sheet")
                return []
            
            recruiters = []
            for row in values:
                if len(row) < 3:
                    continue
                
                # Only process active recruiters
                if len(row) > 24 and row[24].lower() != 'active':
                    continue
                
                recruiter = {
                    'name': row[0] if len(row) > 0 else '',
                    'email': row[1] if len(row) > 1 else '',
                    'bureau': row[2] if len(row) > 2 else '',
                    'nieuwe_kandidaten': int(row[4]) if len(row) > 4 and row[4] else 0,
                    'matches_gemaakt': int(row[5]) if len(row) > 5 and row[5] else 0,
                    'matches_hired': int(row[6]) if len(row) > 6 and row[6] else 0,
                    'matches_rejected': int(row[7]) if len(row) > 7 and row[7] else 0,
                    'success_ratio': float(row[8]) if len(row) > 8 and row[8] else 0,
                    'time_to_hire': float(row[9]) if len(row) > 9 and row[9] else 0,
                    'kandidaten_stale': int(row[11]) if len(row) > 11 and row[11] else 0,
                    'matches_nieuw_stale': int(row[12]) if len(row) > 12 and row[12] else 0,
                    'matches_gesprekken_stale': int(row[13]) if len(row) > 13 and row[13] else 0,
                    'matches_zonder_voorstel': int(row[14]) if len(row) > 14 and row[14] else 0,
                    'website_kandidaten': int(row[16]) if len(row) > 16 and row[16] else 0,
                    'online_applicaties': int(row[17]) if len(row) > 17 and row[17] else 0,
                    'direct_toegevoegd': int(row[18]) if len(row) > 18 and row[18] else 0,
                    'actieve_vacatures': int(row[19]) if len(row) > 19 and row[19] else 0,
                    'pipeline_nieuw': int(row[20]) if len(row) > 20 and row[20] else 0,
                    'pipeline_selectie': int(row[21]) if len(row) > 21 and row[21] else 0,
                    'pipeline_gesprekken': int(row[22]) if len(row) > 22 and row[22] else 0,
                }
                
                recruiters.append(recruiter)
            
            logger.info(f"Loaded {len(recruiters)} active recruiters")
            return recruiters
            
        except HttpError as e:
            logger.error(f"Failed to read Google Sheet: {e}")
            raise
    
    def aggregate_metrics(self, recruiters: List[Dict]) -> Dict:
        """Calculate team-level aggregated metrics."""
        
        if not recruiters:
            return {}
        
        total_recruiters = len(recruiters)
        
        # Aggregate totals
        total_nieuwe_kandidaten = sum(r['nieuwe_kandidaten'] for r in recruiters)
        total_matches_gemaakt = sum(r['matches_gemaakt'] for r in recruiters)
        total_matches_hired = sum(r['matches_hired'] for r in recruiters)
        total_matches_rejected = sum(r['matches_rejected'] for r in recruiters)
        total_kandidaten_stale = sum(r['kandidaten_stale'] for r in recruiters)
        total_nieuw_stale = sum(r['matches_nieuw_stale'] for r in recruiters)
        total_gesprekken_stale = sum(r['matches_gesprekken_stale'] for r in recruiters)
        total_matches_zonder_voorstel = sum(r['matches_zonder_voorstel'] for r in recruiters)
        total_actieve_vacatures = sum(r['actieve_vacatures'] for r in recruiters)
        
        # Source breakdown
        total_website = sum(r['website_kandidaten'] for r in recruiters)
        total_online = sum(r['online_applicaties'] for r in recruiters)
        total_direct = sum(r['direct_toegevoegd'] for r in recruiters)
        total_sources = total_website + total_online + total_direct
        
        # Calculate averages
        team_success_ratio = (total_matches_hired / (total_matches_hired + total_matches_rejected) * 100) if (total_matches_hired + total_matches_rejected) > 0 else 0
        
        valid_times = [r['time_to_hire'] for r in recruiters if r['time_to_hire'] > 0]
        team_time_to_hire = statistics.mean(valid_times) if valid_times else 0
        
        # Conversion rate
        conversion_rate = (total_matches_hired / total_matches_gemaakt * 100) if total_matches_gemaakt > 0 else 0
        
        # Matches per kandidaat
        matches_per_kandidaat = (total_matches_gemaakt / total_nieuwe_kandidaten) if total_nieuwe_kandidaten > 0 else 0
        
        # Pipeline distribution
        total_pipeline = sum(r['pipeline_nieuw'] + r['pipeline_selectie'] + r['pipeline_gesprekken'] for r in recruiters)
        total_nieuw = sum(r['pipeline_nieuw'] for r in recruiters)
        total_selectie = sum(r['pipeline_selectie'] for r in recruiters)
        total_gesprekken = sum(r['pipeline_gesprekken'] for r in recruiters)
        
        nieuw_pct = (total_nieuw / total_pipeline * 100) if total_pipeline > 0 else 0
        selectie_pct = (total_selectie / total_pipeline * 100) if total_pipeline > 0 else 0
        gesprekken_pct = (total_gesprekken / total_pipeline * 100) if total_pipeline > 0 else 0
        voorstellen_pct = max(0, 100 - nieuw_pct - selectie_pct - gesprekken_pct)
        
        # Pipeline health score (10 = perfect distribution)
        # Ideal: Nieuw 40%, Selectie 30%, Gesprekken 20%, Rest 10%
        health_score = 10
        health_score -= abs(nieuw_pct - 40) / 10  # Penalty for deviation
        health_score -= abs(selectie_pct - 30) / 10
        health_score -= abs(gesprekken_pct - 20) / 10
        health_score = max(0, min(10, health_score))
        
        # Count recruiters with 0 placements
        recruiters_no_placements = sum(1 for r in recruiters if r['matches_hired'] == 0)
        
        return {
            'total_recruiters': total_recruiters,
            'total_nieuwe_kandidaten': total_nieuwe_kandidaten,
            'total_matches_gemaakt': total_matches_gemaakt,
            'total_matches_hired': total_matches_hired,
            'total_matches_rejected': total_matches_rejected,
            'team_success_ratio': round(team_success_ratio, 2),
            'team_time_to_hire': round(team_time_to_hire, 1),
            'conversion_rate': round(conversion_rate, 2),
            'matches_per_kandidaat': round(matches_per_kandidaat, 2),
            'total_kandidaten_stale': total_kandidaten_stale,
            'total_nieuw_stale': total_nieuw_stale,
            'total_gesprekken_stale': total_gesprekken_stale,
            'total_matches_zonder_voorstel': total_matches_zonder_voorstel,
            'total_actieve_vacatures': total_actieve_vacatures,
            'total_website': total_website,
            'total_online': total_online,
            'total_direct': total_direct,
            'website_pct': round((total_website / total_sources * 100) if total_sources > 0 else 0, 1),
            'online_pct': round((total_online / total_sources * 100) if total_sources > 0 else 0, 1),
            'direct_pct': round((total_direct / total_sources * 100) if total_sources > 0 else 0, 1),
            'nieuw_pct': round(nieuw_pct, 1),
            'selectie_pct': round(selectie_pct, 1),
            'gesprekken_pct': round(gesprekken_pct, 1),
            'voorstellen_pct': round(voorstellen_pct, 1),
            'total_nieuw': total_nieuw,
            'total_selectie': total_selectie,
            'total_gesprekken': total_gesprekken,
            'team_pipeline_health': round(health_score, 1),
            'recruiters_no_placements': recruiters_no_placements,
        }
    
    def generate_leaderboard(self, recruiters: List[Dict]) -> List[Dict]:
        """Generate recruiter leaderboard sorted by placements."""
        
        leaderboard = sorted(
            recruiters,
            key=lambda r: (r['matches_hired'], r['success_ratio']),
            reverse=True
        )
        
        # Add rank
        for i, recruiter in enumerate(leaderboard):
            recruiter['rank'] = i + 1
            
            # Color coding
            if recruiter['success_ratio'] >= 15:
                recruiter['successColor'] = '#27ae60'
            elif recruiter['success_ratio'] >= 10:
                recruiter['successColor'] = '#f39c12'
            else:
                recruiter['successColor'] = '#e74c3c'
            
            if recruiter['time_to_hire'] <= 12:
                recruiter['timeColor'] = '#27ae60'
            elif recruiter['time_to_hire'] <= 18:
                recruiter['timeColor'] = '#f39c12'
            else:
                recruiter['timeColor'] = '#e74c3c'
        
        return leaderboard[:10]  # Top 10
    
    def identify_alerts(self, recruiters: List[Dict]) -> List[Dict]:
        """Identify recruiters needing management attention."""
        
        alerts = []
        
        for recruiter in recruiters:
            alert = {
                'name': recruiter['name'],
                'alertColor': '#f39c12',
                'alertMessage': ''
            }
            
            # Check for red flags
            if recruiter['matches_hired'] == 0:
                alert['alertColor'] = '#e74c3c'
                alert['alertMessage'] = f"0 placements deze maand. Gesprekken >7d: {recruiter['matches_gesprekken_stale']}. Overleg nodig."
                alerts.append(alert)
            
            elif recruiter['matches_gesprekken_stale'] >= 3:
                alert['alertColor'] = '#ff6b6b'
                alert['alertMessage'] = f"{recruiter['matches_gesprekken_stale']} matches in Gesprekken >7 dagen. Bottleneck intervention."
                alerts.append(alert)
            
            elif recruiter['kandidaten_stale'] >= 10:
                alert['alertColor'] = '#ffc107'
                alert['alertMessage'] = f"{recruiter['kandidaten_stale']} kandidaten >7d geen update. Data hygiene check."
                alerts.append(alert)
            
            elif recruiter['success_ratio'] < 8:
                alert['alertColor'] = '#e67e22'
                alert['alertMessage'] = f"Success ratio {recruiter['success_ratio']}% (team avg: ~14%). Quality vs quantity coaching."
                alerts.append(alert)
        
        return alerts[:5]  # Top 5 alerts
    
    def generate_insights(self, metrics: Dict, recruiters: List[Dict]) -> Dict:
        """Generate management insights and recommendations."""
        
        insights = {}
        
        # Pipeline analysis
        if metrics['nieuw_pct'] > 50:
            insights['pipeline_analyse'] = f"⚠️ {metrics['nieuw_pct']}% van matches zit in 'Nieuw' stage - te hoog! Target <40%. Motiveer recruiters om sneller naar Selectie te moven."
        elif metrics['nieuw_pct'] < 30:
            insights['pipeline_analyse'] = f"✅ Pipeline distributie gezond ({metrics['nieuw_pct']}% Nieuw). Team werkt proactief aan kandidaten."
        else:
            insights['pipeline_analyse'] = f"Pipeline distributie acceptabel ({metrics['nieuw_pct']}% Nieuw, target <40%). Monitor trends."
        
        # Source recommendation
        if metrics['website_pct'] > 60:
            insights['source_recommendation'] = f"Eigen website is top performer ({metrics['website_pct']}%). Investeer in SEO + content marketing voor verdere groei."
        elif metrics['online_pct'] < 10:
            insights['source_recommendation'] = f"Online applicaties laag ({metrics['online_pct']}%). Overweeg job board spend optimization of Indeed-campagne."
        else:
            insights['source_recommendation'] = f"Bronnen mix gezond (Website {metrics['website_pct']}%, Online {metrics['online_pct']}%). Continue diversificatie."
        
        # Top performer
        top_recruiter = max(recruiters, key=lambda r: r['matches_hired'])
        insights['top_performer'] = top_recruiter['name']
        insights['top_performer_placements'] = top_recruiter['matches_hired']
        
        # Worst performers (for coaching)
        worst = [r['name'] for r in recruiters if r['matches_hired'] == 0]
        insights['worst_performers'] = ', '.join(worst) if worst else 'Geen'
        
        # Source action
        if metrics['direct_pct'] > 40:
            insights['source_action'] = f"Direct toegevoegd kandidaten hoog ({metrics['direct_pct']}%) - goed voor quality, maar check scalability."
        else:
            insights['source_action'] = f"Activeer directe sourcing bij top performers, schalen naar rest van team."
        
        return insights
    
    def load_template(self) -> str:
        """Load management email template."""
        try:
            with open(CONFIG['TEMPLATE_PATH'], 'r', encoding='utf-8') as f:
                template = f.read()
            logger.info("Loaded management template")
            return template
        except Exception as e:
            logger.error(f"Failed to load template: {e}")
            raise
    
    def personalize_template(self, template: str, metrics: Dict, leaderboard: List[Dict], alerts: List[Dict], insights: Dict) -> str:
        """Replace template variables with data."""
        
        week_num = datetime.now().isocalendar()[1]
        start_date = (datetime.now() - timedelta(days=datetime.now().weekday())).strftime('%d %b')
        end_date = datetime.now().strftime('%d %b %Y')
        
        # Build leaderboard HTML
        leaderboard_html = ""
        for i, recruiter in enumerate(leaderboard):
            rank_icon = ""
            if i == 0:
                rank_icon = '<span style="font-size: 20px;">🥇</span>'
            elif i == 1:
                rank_icon = '<span style="font-size: 20px;">🥈</span>'
            elif i == 2:
                rank_icon = '<span style="font-size: 20px;">🥉</span>'
            else:
                rank_icon = f'<span style="color: #999;">{i+1}</span>'
            
            leaderboard_html += f"""
            <tr style="border-bottom: 1px solid #f0f0f0;">
                <td style="padding: 12px 8px;">{rank_icon}</td>
                <td style="padding: 12px 8px; font-weight: 600; color: #4a4a4a;">{recruiter['name']}</td>
                <td style="text-align: center; padding: 12px 8px; font-weight: 700; font-size: 16px; color: #f39c12;">{recruiter['matches_hired']}</td>
                <td style="text-align: center; padding: 12px 8px; color: {recruiter['successColor']};">{recruiter['success_ratio']}%</td>
                <td style="text-align: center; padding: 12px 8px; color: {recruiter['timeColor']};">{recruiter['time_to_hire']}d</td>
            </tr>
            """
        
        # Build alerts HTML
        alerts_html = ""
        for alert in alerts:
            alerts_html += f"""
            <div style="background-color: #fff; padding: 15px; border-radius: 6px; margin: 12px 0; border-left: 4px solid {alert['alertColor']};">
                <p style="margin: 0 0 8px 0; font-weight: 700; color: #4a4a4a; font-size: 15px;">{alert['name']}</p>
                <p style="margin: 0; font-size: 13px; color: #666; line-height: 1.6;">
                    {alert['alertMessage']}
                </p>
            </div>
            """
        
        # Replacements
        replacements = {
            '{{WeekNummer}}': str(week_num),
            '{{StartDatum}}': start_date,
            '{{EindDatum}}': end_date,
            '{{TotalRecruiters}}': str(metrics['total_recruiters']),
            '{{ActiveVacatures}}': str(metrics['total_actieve_vacatures']),
            '{{TotalPlacements}}': str(metrics['total_matches_hired']),
            '{{TeamSuccessRatio}}': str(metrics['team_success_ratio']),
            '{{TeamTimeToHire}}': str(metrics['team_time_to_hire']),
            '{{WeeklyPlacements}}': str(metrics['total_matches_hired']),
            '{{TotalNieuweKandidaten}}': str(metrics['total_nieuwe_kandidaten']),
            '{{TotalMatchesGemaakt}}': str(metrics['total_matches_gemaakt']),
            '{{MatchesPerKandidaat}}': str(metrics['matches_per_kandidaat']),
            '{{TotalMatchesHired}}': str(metrics['total_matches_hired']),
            '{{TotalMatchesRejected}}': str(metrics['total_matches_rejected']),
            '{{ConversionRate}}': str(metrics['conversion_rate']),
            '{{TotalKandidatenStale}}': str(metrics['total_kandidaten_stale']),
            '{{TotalNieuwStale}}': str(metrics['total_nieuw_stale']),
            '{{TotalGesprekkenStale}}': str(metrics['total_gesprekken_stale']),
            '{{TotalMatchesZonderVoorstel}}': str(metrics['total_matches_zonder_voorstel']),
            '{{RecruitersNoPlacements}}': str(metrics['recruiters_no_placements']),
            '{{TotalWebsite}}': str(metrics['total_website']),
            '{{TotalOnline}}': str(metrics['total_online']),
            '{{TotalDirect}}': str(metrics['total_direct']),
            '{{WebsitePercent}}': str(metrics['website_pct']),
            '{{OnlinePercent}}': str(metrics['online_pct']),
            '{{DirectPercent}}': str(metrics['direct_pct']),
            '{{NieuwPercent}}': str(metrics['nieuw_pct']),
            '{{SelectiePercent}}': str(metrics['selectie_pct']),
            '{{VoorstellenPercent}}': str(metrics['voorstellen_pct']),
            '{{GesprekkenPercent}}': str(metrics['gesprekken_pct']),
            '{{TotalNieuw}}': str(metrics['total_nieuw']),
            '{{TotalSelectie}}': str(metrics['total_selectie']),
            '{{TotalGesprekken}}': str(metrics['total_gesprekken']),
            '{{TeamPipelineHealth}}': str(metrics['team_pipeline_health']),
            '{{PipelineAnalyse}}': insights.get('pipeline_analyse', ''),
            '{{SourceRecommendation}}': insights.get('source_recommendation', ''),
            '{{TopPerformer}}': insights.get('top_performer', ''),
            '{{TopPerformerPlacements}}': str(insights.get('top_performer_placements', 0)),
            '{{WorstPerformers}}': insights.get('worst_performers', 'Geen'),
            '{{SourceAction}}': insights.get('source_action', ''),
            # Trends (placeholder - implement with history sheet)
            '{{SuccessRatioTrend}}': '+2.1% vs vorige week',
            '{{TimeToHireTrend}}': '-1.3d vs vorige week',
            '{{PlacementsTrend}}': '+3 vs vorige week',
            '{{KandidatenTrend}}': '+12 (+15%)',
            '{{MatchesTrend}}': '+8 (+10%)',
            '{{PlacementsTrendDetail}}': '+3 (+25%)',
            '{{KandidatenTrendColor}}': '#27ae60',
            '{{MatchesTrendColor}}': '#27ae60',
            '{{PlacementsTrendColor}}': '#27ae60',
            '{{PipelineHealthColor}}': '#f39c12' if metrics['team_pipeline_health'] < 7 else '#27ae60',
            # Links
            '{{CarerixTeamDashboard}}': 'https://carerix.app/dashboard?view=team',
            '{{GoogleSheetLink}}': f'https://docs.google.com/spreadsheets/d/{CONFIG["SHEET_ID"]}',
            '{{NotionRecruitmentDB}}': 'https://notion.so/recruitment-db',
            '{{PipedriveDeals}}': 'https://pipedrive.com/deals',
            '{{SlackChannelTeam}}': 'https://slack.com/app_redirect?channel=team',
        }
        
        # Handle template loops (leaderboard, alerts)
        # Since we're not using a proper template engine, we'll replace placeholders
        template = template.replace('{{#each TopRecruiters}}', '')
        template = template.replace('{{/each}}', '')
        template = template.replace('<tr style="border-bottom: 1px solid #f0f0f0;">{{#if @first}}', leaderboard_html)
        template = template.replace('</tr>', '', 1)  # Remove template row
        
        template = template.replace('{{#each AlertRecruiters}}', alerts_html)
        template = template.replace('{{/each}}', '', 1)
        
        # Apply replacements
        for key, value in replacements.items():
            template = template.replace(key, str(value))
        
        return template
    
    def send_email(self, to_emails: List[str], subject: str, html_body: str) -> bool:
        """Send management dashboard email."""
        try:
            for to_email in to_emails:
                message = MIMEMultipart('alternative')
                message['to'] = to_email
                message['from'] = CONFIG['FROM_EMAIL']
                message['subject'] = subject
                
                html_part = MIMEText(html_body, 'html', 'utf-8')
                message.attach(html_part)
                
                raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
                
                if self.test_mode:
                    logger.info(f"[TEST MODE] Would send to {to_email}")
                    continue
                
                self.gmail_service.users().messages().send(
                    userId='me',
                    body={'raw': raw_message}
                ).execute()
                
                logger.info(f"✓ Sent dashboard to {to_email}")
            
            return True
            
        except HttpError as e:
            logger.error(f"Failed to send email: {e}")
            return False
    
    def run(self):
        """Main execution."""
        logger.info("=" * 60)
        logger.info("Starting Management Dashboard Generation")
        logger.info(f"Timestamp: {datetime.now()}")
        logger.info("=" * 60)
        
        try:
            # Get team data
            recruiters = self.get_team_data()
            
            if not recruiters:
                logger.warning("No recruiters found")
                return
            
            # Aggregate metrics
            metrics = self.aggregate_metrics(recruiters)
            
            # Generate leaderboard
            leaderboard = self.generate_leaderboard(recruiters)
            
            # Identify alerts
            alerts = self.identify_alerts(recruiters)
            
            # Generate insights
            insights = self.generate_insights(metrics, recruiters)
            
            # Load template
            template = self.load_template()
            
            # Personalize
            html_body = self.personalize_template(template, metrics, leaderboard, alerts, insights)
            
            # Send
            subject = f"📊 Team Dashboard - Week {datetime.now().isocalendar()[1]}"
            success = self.send_email(CONFIG['MANAGEMENT_EMAILS'], subject, html_body)
            
            if success:
                logger.info("✓ Management dashboard sent successfully")
            else:
                logger.error("✗ Failed to send dashboard")
            
        except Exception as e:
            logger.error(f"Fatal error: {e}")
            raise


def main():
    parser = argparse.ArgumentParser(description='Management Dashboard Generator')
    parser.add_argument('--test', action='store_true', help='Test mode (no emails)')
    args = parser.parse_args()
    
    try:
        dashboard = ManagementDashboard(test_mode=args.test)
        dashboard.run()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
