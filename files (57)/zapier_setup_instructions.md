# ZAPIER ZAP SETUP - CARERIX WEKELIJKSE REMINDER
## Test Version: 1 Recruiter (Warts)

---

## ZAP OVERZICHT
**Naam:** Carerix Weekly Reminder - Warts Test
**Status:** Test (later schedule naar vrijdag 09:00)
**Frequency:** Manual trigger eerst, dan Weekly (Fridays 09:00 CET)

---

## ZAP CONFIGURATIE

### TRIGGER: Schedule by Zapier
**Setup:**
1. Kies "Schedule by Zapier"
2. Event: "Every Week"
3. Configuratie:
   - Day of Week: Friday
   - Time: 09:00
   - Timezone: (GMT+01:00) Amsterdam, Berlin, Rome, Stockholm, Vienna
   
**Voor TEST (vandaag):**
- Gebruik "Manual Trigger" eerst
- Later omzetten naar Schedule

---

### ACTION 1: Google Sheets - Lookup Spreadsheet Row
**Setup:**
1. Kies "Google Sheets"
2. Action: "Lookup Spreadsheet Row"
3. Account: Verbind je Google account (artsrecruitin@gmail.com)
4. Configuratie:
   - Spreadsheet: "Carerix Reminder Test" (moet je eerst aanmaken)
   - Worksheet: "Sheet1"
   - Lookup Column: "Email"
   - Lookup Value: warts@recruitin.nl
   - Return First Match: Yes

**Test:** Dit moet Warts' data returnen (12 kandidaten, 5 stale)

---

### ACTION 2: Gmail - Send Email
**Setup:**
1. Kies "Gmail"
2. Action: "Send Email"
3. Account: Verbind artsrecruitin@gmail.com
4. Configuratie:
   
   **To:** {{Email from Google Sheets}} = warts@recruitin.nl
   
   **From:** artsrecruitin@gmail.com
   
   **Subject:** 🗓️ Vrijdag Check: Update je Carerix kandidaten
   
   **Body Type:** HTML
   
   **Body:** [Zie hieronder - HTML template met variabelen]

---

### EMAIL BODY (HTML) - KOPIEER IN ZAPIER:

```html
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px;">
    
    <div style="background-color: #f8f9fa; border-left: 4px solid #0066cc; padding: 20px; margin-bottom: 20px; border-radius: 4px;">
        <h2 style="margin-top: 0; color: #0066cc;">🗓️ Vrijdag Check: Update je Carerix kandidaten</h2>
    </div>
    
    <p style="font-size: 16px;">Hi <strong>{{Recruiter Name from Google Sheets}}</strong>,</p>
    
    <p style="font-size: 16px;">Reminder voor het weekend:</p>
    
    <div style="background-color: #e7f3ff; padding: 20px; border-radius: 8px; margin: 20px 0;">
        <h3 style="margin-top: 0; color: #0066cc;">📊 Je huidige status:</h3>
        <ul style="font-size: 16px; line-height: 1.8;">
            <li><strong>Openstaande kandidaten:</strong> {{Openstaande Kandidaten from Google Sheets}}</li>
            <li><strong>Kandidaten &gt;7 dagen geen update:</strong> <span style="color: #d63031; font-weight: bold;">{{Kandidaten >7 dagen from Google Sheets}}</span></li>
        </ul>
    </div>
    
    <div style="background-color: #d4edda; border-left: 4px solid #28a745; padding: 15px; margin: 20px 0; border-radius: 4px;">
        <p style="margin: 0; font-size: 16px;"><strong>✅ Actie:</strong> Update kandidaat statussen in Carerix voor maandag</p>
    </div>
    
    <div style="background-color: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin: 20px 0; border-radius: 4px;">
        <p style="margin: 0 0 10px 0; font-size: 16px;"><strong>💡 Tip van de week:</strong></p>
        <p style="margin: 0; font-size: 15px; color: #555;">Stuur een kort bericht naar kandidaten die je al &gt;7 dagen niet hebt gesproken - houdt ze warm en toont betrokkenheid.</p>
    </div>
    
    <p style="font-size: 16px; margin-top: 30px;">Fijn weekend!</p>
    
    <hr style="border: none; border-top: 1px solid #ddd; margin: 30px 0;">
    
    <p style="font-size: 13px; color: #888;">
        Deze reminder krijg je elke vrijdag om 09:00.<br>
        Vragen? Reply op deze mail.
    </p>
    
</body>
</html>
```

**LET OP:** Vervang de {{placeholder}} tekst met de juiste Zapier variabelen:
- `{{Recruiter Name from Google Sheets}}` = Column "Recruiter Name"
- `{{Openstaande Kandidaten from Google Sheets}}` = Column "Openstaande Kandidaten"
- `{{Kandidaten >7 dagen from Google Sheets}}` = Column "Kandidaten >7 dagen"

---

### ACTION 3: Google Sheets - Update Spreadsheet Row
**Setup:**
1. Kies "Google Sheets"
2. Action: "Update Spreadsheet Row"
3. Account: Zelfde Google account
4. Configuratie:
   - Spreadsheet: "Carerix Reminder Test"
   - Worksheet: "Sheet1"
   - Row: {{Row number from Action 1}}
   - Status: Sent {{Current Date/Time}}

**Dit tracked wanneer email verstuurd is.**

---

## SETUP STAPPEN IN VOLGORDE

### STAP 1: GOOGLE SHEET AANMAKEN
1. Ga naar Google Sheets: sheets.google.com
2. Nieuwe sheet: "Carerix Reminder Test"
3. Kopieer deze data in Sheet1:

| Recruiter Name | Email              | Openstaande Kandidaten | Kandidaten >7 dagen | Last Update | Status | Notes                              |
|----------------|--------------------|-----------------------|---------------------|-------------|--------|------------------------------------|
| Warts          | warts@recruitin.nl | 12                    | 5                   | 2025-10-09  | Active | Test recruiter - dummy data        |

4. Share sheet met je Zapier account (of maak publiek voor Zapier access)

---

### STAP 2: ZAPIER ACCOUNT
1. Ga naar zapier.com
2. Log in (of maak free account met artsrecruitin@gmail.com)
3. Klik "Create Zap"

---

### STAP 3: TRIGGER SETUP
1. Search "Schedule by Zapier"
2. Voor TEST: Kies "Manual Trigger" (skip schedule)
3. Later: Change naar "Every Week" (vrijdag 09:00)

---

### STAP 4: GOOGLE SHEETS LOOKUP
1. Add action: "Google Sheets"
2. "Lookup Spreadsheet Row"
3. Connect Google account (artsrecruitin@gmail.com)
4. Select spreadsheet: "Carerix Reminder Test"
5. Lookup Column: Email
6. Lookup Value: warts@recruitin.nl
7. Test action → Moet Warts data tonen

---

### STAP 5: GMAIL SEND
1. Add action: "Gmail"
2. "Send Email"
3. Connect Gmail (artsrecruitin@gmail.com)
4. To: {{Email from Step 4}}
5. Subject: 🗓️ Vrijdag Check: Update je Carerix kandidaten
6. Body: [Kopieer HTML van boven, vervang {{placeholders}}]
7. Test action → Email naar Warts verstuurd!

---

### STAP 6: UPDATE TRACKING (OPTIONEEL)
1. Add action: "Google Sheets"
2. "Update Spreadsheet Row"
3. Row: {{Row from Step 4}}
4. Status column: "Sent {{current time}}"

---

### STAP 7: PUBLISH & TEST
1. Klik "Publish" (turn Zap ON)
2. Voor test: Trigger manually
3. Check: Email bij Warts ontvangen?
4. Check: Sheet updated met "Sent" timestamp?

---

### STAP 8: SCHEDULE (NA SUCCESVOLLE TEST)
1. Edit Zap
2. Change trigger: Manual → Schedule
3. Every Week, Friday, 09:00 CET
4. Save & re-publish

---

## TROUBLESHOOTING

### Email niet ontvangen?
- Check Gmail spam folder (Warts)
- Check Zapier "Task History" voor errors
- Verify Gmail account connected correct
- Check Google Sheets data (Email spelled correct?)

### Variabelen niet replaced?
- In Zapier body editor: Click field → Select variable from dropdown
- Don't manually type {{variable}} - use Zapier's variable picker
- Test each step individually

### Sheet niet gevonden?
- Verify Google Sheets permission (Zapier needs access)
- Share sheet with your Zapier-connected email
- Or make sheet "Anyone with link can view"

---

## KOSTEN TRACKING

**Free tier Zapier:**
- 100 tasks/maand gratis
- 1 email/week = 4 tasks/maand ✅ Ruim binnen limiet

**Als je >100 tasks nodig hebt (later met 8 recruiters):**
- 8 recruiters × 4 weken = 32 tasks/maand
- Still within free tier! ✅

---

## NEXT STEPS NA TEST

1. ✅ Warts feedback: Email ontvangen? Tone OK? Duidelijk?
2. Iterate email content if needed
3. Volgende week: Vul echte Carerix data in Sheet (donderdag)
4. Week 3: Add 7 andere recruiters (scale to team)
5. Week 6-8: Plan Carerix API integration (Phase 2)

---

## SUPPORT

**Hulp nodig?**
- Zapier help docs: zapier.com/help
- Google Sheets docs: support.google.com/docs
- Of vraag mij! 😊

**Credentials needed:**
- Google Account: artsrecruitin@gmail.com (already active)
- Zapier Account: Free signup (5 min)
- Carerix: Alleen voor data export (later)
