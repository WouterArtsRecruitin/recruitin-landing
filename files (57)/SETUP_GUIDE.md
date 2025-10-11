# CARERIX WEEKLY REMINDER - CLAUDE CODE SETUP GUIDE
## Volledige Automatisering met Python

---

## 📋 OVERZICHT

**Wat dit script doet:**
1. Leest recruiter data uit Google Sheets
2. Personaliseert branded email template per recruiter
3. Verstuurt emails via Gmail API
4. Logt verzonden emails terug naar Sheet
5. Rotating weekly tips (data-driven)
6. Error handling & logging

**Voordelen vs Zapier:**
- ✅ Geen Zapier kosten (€0-29/maand)
- ✅ Volledige controle over logic
- ✅ Complexere personalisatie mogelijk
- ✅ Makkelijk uitbreiden met Carerix API (later)
- ✅ Runs via cron/scheduler (fully automated)

---

## 🚀 STAP 1: GOOGLE CLOUD PROJECT SETUP (15 min)

### **1.1 Create Google Cloud Project**

1. Ga naar https://console.cloud.google.com
2. Klik "New Project" (top dropdown)
3. Project naam: "Carerix Reminders"
4. Create project

### **1.2 Enable APIs**

1. In je nieuwe project, ga naar "APIs & Services" → "Library"
2. Zoek en enable:
   - **Google Sheets API**
   - **Gmail API**

### **1.3 Create Service Account**

1. Ga naar "APIs & Services" → "Credentials"
2. Klik "Create Credentials" → "Service Account"
3. Vul in:
   - Service account name: `carerix-reminder-bot`
   - Service account ID: (auto-filled)
   - Click "Create and Continue"
4. Grant role: "Editor" (for Sheets access)
5. Click "Done"

### **1.4 Create Service Account Key**

1. In "Credentials", klik op je nieuwe service account email
2. Ga naar "Keys" tab
3. "Add Key" → "Create new key"
4. Key type: **JSON**
5. Download het JSON file → Save as `credentials.json`

**⚠️ BELANGRIJK:** Dit bestand bevat geheime credentials! Never commit to Git!

---

## 🚀 STAP 2: GOOGLE SHEET SETUP (5 min)

### **2.1 Create/Update Sheet**

1. Open https://sheets.google.com
2. Create nieuwe sheet: "Carerix Weekly Reminders"
3. Copy deze columns in eerste row (header):

```
Recruiter Name | Email | Bureau | Week | Nieuwe Kandidaten | Matches Gemaakt | Matches Hired | Matches Rejected | Success Ratio % | Time to Hire Days | Time to Reject Days | Kandidaten Stale >7d | Matches Nieuw >3d | Matches Gesprekken >7d | Matches Zonder Voorstel | Interviews Feedback Open | Website Kandidaten | Online Applicaties | Direct Toegevoegd | Actieve Vacatures | Pipeline Nieuw % | Pipeline Selectie % | Pipeline Gesprekken % | Pipeline Health Score | Status | Last Sent | Notes
```

4. Vul Week 1 test data (voor Warts):

```
Warts | warts@recruitin.nl | JDJ - J. de jonge | Week 41 | 15 | 17 | 4 | 25 | 13.79 | 15.69 | 2.54 | 8 | 12 | 5 | 3 | 2 | 15 | 0 | 15 | 6 | 80 | 8 | 8 | 6.5 | Active | | Test recruiter
```

### **2.2 Share Sheet with Service Account**

1. Get your service account email from `credentials.json`:
   - Open JSON file, find `"client_email"` value
   - Example: `carerix-reminder-bot@project-id.iam.gserviceaccount.com`

2. In Google Sheet, klik "Share" button
3. Add service account email
4. Permissions: **Editor**
5. Uncheck "Notify people" (it's a bot)
6. Share

### **2.3 Get Sheet ID**

1. Look at Sheet URL:
   ```
   https://docs.google.com/spreadsheets/d/SHEET_ID_HERE/edit
   ```
2. Copy the `SHEET_ID_HERE` part
3. You'll need this for script config

---

## 🚀 STAP 3: GMAIL SETUP (10 min)

### **3.1 Gmail API Authorization**

**Option A: Service Account with Domain-Wide Delegation** (Recommended voor workspace)

1. In Google Cloud Console → Service Account details
2. Enable "Domain-wide delegation"
3. In Google Workspace Admin Console:
   - Security → API Controls → Domain-wide Delegation
   - Add service account client ID
   - Scopes: `https://www.googleapis.com/auth/gmail.send`

**Option B: OAuth 2.0** (Simpeler voor testing)

1. APIs & Services → Credentials
2. Create OAuth 2.0 Client ID
3. Application type: Desktop app
4. Download JSON
5. Use `google-auth-oauthlib` flow (I'll provide code)

**Voor deze guide gebruiken we OAuth (simpeler testing).**

### **3.2 Upload Logo to Hosting**

De email template references: `https://your-domain.com/logo_recruitin.png`

**Snelste oplossing:**
1. Upload `Logo_liggend.png` naar:
   - Cloudflare R2 (gratis)
   - Imgur
   - GitHub repo (public)
   - Of eigen website

2. Update HTML template met echte URL

---

## 🚀 STAP 4: SCRIPT SETUP (10 min)

### **4.1 Install Dependencies**

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install required packages
pip install --upgrade google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

### **4.2 File Structure**

Create folder structure:
```
carerix_automation/
├── carerix_weekly_reminder.py   # Main script
├── recruitin_branded_email.html # Email template
├── credentials.json             # Service account key (NEVER commit!)
├── requirements.txt             # Dependencies
└── .gitignore                   # Ignore credentials!
```

### **4.3 Update Script Config**

Edit `carerix_weekly_reminder.py`, find `CONFIG` dict:

```python
CONFIG = {
    'SHEET_ID': 'YOUR_SHEET_ID_HERE',  # From Step 2.3
    'SHEET_NAME': 'Sheet1',             # Or your sheet name
    'FROM_EMAIL': 'artsrecruitin@gmail.com',
    'TEMPLATE_PATH': './recruitin_branded_email.html',
    'CREDENTIALS_PATH': './credentials.json',
    'LOG_FILE': './carerix_reminder.log',
    'SCOPES': [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/gmail.send'
    ]
}
```

### **4.4 Update Email Template**

Edit `recruitin_branded_email.html`:

Find line:
```html
<img src="https://your-domain.com/logo_recruitin.png" alt="Recruitin" />
```

Replace with actual hosted logo URL (from Step 3.2).

---

## 🚀 STAP 5: TESTING (10 min)

### **5.1 Dry Run (No Emails)**

```bash
python carerix_weekly_reminder.py --test
```

**Expected output:**
```
2025-10-11 10:00:00 - INFO - Initializing CarerixReminderBot (test_mode=True)
2025-10-11 10:00:01 - INFO - Successfully authenticated with Google APIs
2025-10-11 10:00:02 - INFO - Loaded 1 active recruiters from Sheet
2025-10-11 10:00:02 - INFO - Loaded email template
2025-10-11 10:00:02 - INFO - [TEST MODE] Would send email to warts@recruitin.nl
2025-10-11 10:00:02 - INFO - SUMMARY
2025-10-11 10:00:02 - INFO - ✓ Sent successfully: 1
```

### **5.2 Send Test Email (Real)**

```bash
python carerix_weekly_reminder.py
```

**Check:**
- ✅ Email ontvangen bij warts@recruitin.nl?
- ✅ Branded correct (Recruitin kleuren/logo)?
- ✅ Data correct (15 kandidaten, etc)?
- ✅ Google Sheet updated met timestamp in "Last Sent"?

---

## 🚀 STAP 6: AUTOMATION (Cron Schedule)

### **Option A: Linux/Mac Cron**

```bash
# Edit crontab
crontab -e

# Add this line (runs every Friday at 09:00)
0 9 * * 5 cd /path/to/carerix_automation && /path/to/venv/bin/python carerix_weekly_reminder.py >> /path/to/cron.log 2>&1
```

### **Option B: Render Cron Job** (Cloud, €0/maand voor 1x/week)

1. Sign up at https://render.com
2. Create new "Cron Job"
3. Connect GitHub repo (or manual deploy)
4. Schedule: `0 9 * * 5` (Every Friday 09:00 CET)
5. Command: `python carerix_weekly_reminder.py`
6. Deploy

**Voordelen Render:**
- ✅ No server maintenance
- ✅ Logs in dashboard
- ✅ Email alerts on failures
- ✅ Free tier sufficient (1 job/week)

### **Option C: GitHub Actions** (Gratis)

Create `.github/workflows/carerix-reminder.yml`:

```yaml
name: Carerix Weekly Reminder

on:
  schedule:
    - cron: '0 9 * * 5'  # Every Friday 09:00 UTC (adjust for CET)
  workflow_dispatch:  # Manual trigger

jobs:
  send-reminders:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      
      - name: Install dependencies
        run: |
          pip install --upgrade google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
      
      - name: Run reminder script
        env:
          GOOGLE_CREDENTIALS: ${{ secrets.GOOGLE_CREDENTIALS }}
          SHEET_ID: ${{ secrets.SHEET_ID }}
        run: |
          echo "$GOOGLE_CREDENTIALS" > credentials.json
          python carerix_weekly_reminder.py
```

**Setup:**
1. Add secrets in GitHub repo settings:
   - `GOOGLE_CREDENTIALS`: Paste credentials.json content
   - `SHEET_ID`: Your Sheet ID
2. Push to GitHub
3. Actions run automatically every Friday

---

## 🚀 STAP 7: SCALING TO 8 RECRUITERS (5 min)

### **7.1 Add Recruiters to Sheet**

Add rows voor alle 8 recruiters:

```
Warts | warts@recruitin.nl | ... | Active
Remco Wijk | remco@recruitin.nl | ... | Active
[6 more recruiters]
```

### **7.2 Test Run**

```bash
python carerix_weekly_reminder.py --test
```

Should show:
```
INFO - Loaded 8 active recruiters from Sheet
INFO - [TEST MODE] Would send email to warts@recruitin.nl
INFO - [TEST MODE] Would send email to remco@recruitin.nl
[...]
INFO - ✓ Sent successfully: 8
```

### **7.3 Go Live**

```bash
python carerix_weekly_reminder.py
```

**All 8 recruiters** krijgen nu personalized emails! 🎉

---

## 🔥 ADVANCED: CARERIX API INTEGRATION (Phase 2)

### **Update Script for API (Later)**

```python
import requests

def fetch_carerix_data(recruiter_id: str) -> Dict:
    """Fetch real-time data from Carerix API."""
    url = f"https://api.carerix.com/v1/recruiters/{recruiter_id}/stats"
    headers = {"Authorization": f"Bearer {CARERIX_API_TOKEN}"}
    
    response = requests.get(url, headers=headers)
    return response.json()

# In bot.run(), replace Sheet reading with:
for recruiter in recruiters:
    live_data = fetch_carerix_data(recruiter['carerix_id'])
    recruiter.update(live_data)  # Merge API data
    # Continue with email sending...
```

**Benefits:**
- ❌ No manual Sheet updates (Donderdag 17:00)
- ✅ Real-time data
- ✅ Scalable to 100+ recruiters
- ✅ No human error

---

## 📊 MONITORING & MAINTENANCE

### **Check Logs**

```bash
tail -f carerix_reminder.log
```

### **Common Errors**

**Error: "Permission denied" for Sheets**
→ Check service account has Editor access to Sheet

**Error: "Failed to send email"**
→ Check Gmail API enabled + OAuth consent

**Error: "Template not found"**
→ Check file paths in CONFIG

### **Weekly Health Check**

Every Friday 09:15 (after run):
1. Check logs for errors
2. Verify all emails sent (Sheet "Last Sent" updated)
3. Ask 1-2 recruiters for feedback

---

## 💰 COST BREAKDOWN

```
Setup (eenmalig):
├── Development: 2 uur × €75 = €150 (already done!)
├── Google Cloud: €0 (free tier)
├── Testing: 1 uur × €75 = €75
└── Total: €225

Monthly Recurring:
├── Google Cloud (Sheets + Gmail API): €0 (within free tier)
├── Hosting/Cron:
│   ├── Render Cron: €0 (1 job/week)
│   ├── GitHub Actions: €0 (free tier)
│   └── VPS/Cron: €0 (if existing server)
└── Total: €0/maand 🎉

At Scale (8 recruiters × 52 weeks = 416 emails/year):
└── Still €0/maand (well within free tiers)
```

**Savings vs Zapier:**
- Zapier Starter: €29/maand × 12 = **€348/jaar**
- This solution: **€0/jaar**
- **ROI Year 1: €348 saved** 💰

---

## 🎯 TROUBLESHOOTING

### **Gmail "Access Blocked" Error**

If Gmail blocks sending:
1. Go to https://myaccount.google.com/security
2. "Less secure app access" → Enable (if available)
3. Or use OAuth 2.0 flow (recommended)

### **Sheet Not Updating**

Check:
- Service account has Editor permissions
- Sheet ID correct in script
- Column count matches (26+ columns)

### **Email Not Personalized**

Check:
- Template variables match script replacements
- Sheet data not empty (no blank cells)
- Recruiter status = "Active"

---

## ✅ FINAL CHECKLIST

**Before Go-Live:**
- [ ] Google Cloud Project created + APIs enabled
- [ ] Service account created + JSON downloaded
- [ ] Google Sheet created + shared with service account
- [ ] Sheet filled with test data (Warts)
- [ ] credentials.json in script folder
- [ ] Logo uploaded + URL in template
- [ ] Script config updated (Sheet ID, etc)
- [ ] Dependencies installed (`pip install ...`)
- [ ] Test run successful (`--test` flag)
- [ ] Real email sent + received (Warts)
- [ ] Sheet updated with timestamp
- [ ] Cron/scheduler configured
- [ ] Monitoring setup (logs, alerts)

**Go-Live:**
- [ ] Add all 8 recruiters to Sheet
- [ ] Test with `--test` flag
- [ ] Send real batch
- [ ] Verify all 8 emails sent
- [ ] Get feedback from 2-3 recruiters
- [ ] Iterate based on feedback

---

## 🚀 READY TO GO!

**Estimated Total Setup Time:**
- Google Cloud + APIs: 15 min
- Sheet setup: 5 min
- Gmail setup: 10 min
- Script config: 10 min
- Testing: 10 min
- Automation setup: 10 min (Render or GitHub Actions)
- **Total: ~60 minutes** (vs 20 min for Zapier, but €348/jaar cheaper!)

**Next Steps:**
1. Start met Stap 1 (Google Cloud)
2. Work through guide step-by-step
3. Test with Warts first
4. Scale to 8 recruiters
5. Automate with cron/Render/GitHub Actions
6. Monitor & iterate

**Questions? Issues? → artsrecruitin@gmail.com** 

Let's automate! 🚀
