# ZAPIER SETUP GUIDE: CARERIX WEEKLY REMINDER
## Test Version - Single Recruiter (Warts)

---

## VEREISTEN
- Zapier account (Free tier is OK)
- Google account met Sheets access
- Gmail: artsrecruitin@gmail.com (connected to Zapier)

---

## STAP-VOOR-STAP SETUP

### STAP 1: GOOGLE SHEET IMPORTEREN

1. Ga naar Google Sheets: https://sheets.google.com
2. Maak nieuwe sheet: "Carerix Weekly Reminder - Test"
3. Importeer data uit bestand: carerix_reminder_test.csv
   - Of handmatig kopieren:
   
   ```
   | Recruiter Name | Email              | Openstaande Kandidaten | Kandidaten >7 dagen | Last Update | Status | Timestamp |
   |----------------|--------------------| -----------------------|---------------------|-------------|--------|-----------|
   | Warts          | warts@recruitin.nl | 12                     | 5                   | 2025-10-09  | Active |           |
   ```

4. Sheet ID ophalen uit URL: 
   - URL: https://docs.google.com/spreadsheets/d/[SHEET_ID]/edit
   - Bewaar deze SHEET_ID voor Zapier

5. Share sheet met jezelf (artsrecruitin@gmail.com) - edit rights

---

### STAP 2: ZAPIER ZAP MAKEN

#### LOGIN & NIEUWE ZAP
1. Ga naar: https://zapier.com
2. Login met je account (of maak gratis account)
3. Klik "Create Zap" (linkerbovenhoek)

---

#### TRIGGER: SCHEDULE BY ZAPIER

**Voor TEST (direct versturen):**
1. Search trigger: "Schedule by Zapier"
2. Selecteer event: "Every Day" 
3. Klik "Continue"
4. Time of Day: "09:00" 
5. Timezone: "Europe/Amsterdam"
6. Day(s): Leave empty (every day for test)
7. Klik "Test trigger" → Should show test datetime
8. Klik "Continue"

**LATER (production - alleen vrijdag):**
- Change Time of Day: "09:00"
- Day(s): Selecteer alleen "Friday"

---

#### ACTION 1: GOOGLE SHEETS - LOOKUP SPREADSHEET ROW

1. Search app: "Google Sheets"
2. Event: "Lookup Spreadsheet Row"
3. Klik "Continue"
4. Sign in: Connect je Google account (artsrecruitin@gmail.com)
5. Configure:
   - Drive: "My Google Drive"
   - Spreadsheet: Selecteer "Carerix Weekly Reminder - Test"
   - Worksheet: "Sheet1" (of eerste tab naam)
   - Lookup Column: "Status"
   - Lookup Value: "Active"
   - (Dit vindt alle actieve recruiters - nu alleen Warts)
6. Klik "Test step" 
   - Should return: Warts, warts@recruitin.nl, 12, 5, etc.
7. Klik "Continue"

---

#### ACTION 2: GMAIL - SEND EMAIL

1. Search app: "Gmail"
2. Event: "Send Email"
3. Klik "Continue"
4. Sign in: Connect artsrecruitin@gmail.com
5. Configure:

   **To:** (click "+" en selecteer uit Sheets data)
   - Select: "Email" (van vorige step) → warts@recruitin.nl

   **Subject:**
   ```
   🗓️ Vrijdag Check: Update je Carerix kandidaten
   ```

   **Body Type:** "Plain" (of "HTML" als je HTML wil)

   **Body (Plain Text versie):**
   ```
   Hi {{Recruiter Name}},

   Reminder voor het weekend:

   📊 Je huidige status:
   • Openstaande kandidaten: {{Openstaande Kandidaten}}
   • Kandidaten >7 dagen geen update: {{Kandidaten >7 dagen}}

   ✅ Actie: Update kandidaat statussen in Carerix voor maandag

   💡 Tip van de week:
   Stuur een kort bericht naar kandidaten die je al >7 dagen niet hebt gesproken - houdt ze warm en toont betrokkenheid.

   Fijn weekend!

   ---
   Deze reminder krijg je elke vrijdag om 09:00.
   Vragen? Reply op deze mail.
   ```

   **LET OP:** De {{placeholders}} vul je in door te klikken op "+" en data te selecteren uit vorige step:
   - {{Recruiter Name}} → Selecteer "Recruiter Name" uit Sheets
   - {{Openstaande Kandidaten}} → Selecteer "Openstaande Kandidaten" uit Sheets  
   - {{Kandidaten >7 dagen}} → Selecteer "Kandidaten >7 dagen" uit Sheets

   **From (optioneel):**
   - Leave default (artsrecruitin@gmail.com)
   - Of specify: "Arts Recruitment <artsrecruitin@gmail.com>"

6. Klik "Test step"
   - Zapier stuurt TEST EMAIL naar warts@recruitin.nl
   - ⚠️ DIT VERSTUURT EEN ECHTE EMAIL!
   - Check inbox Warts of email aankwam

7. Klik "Continue"

---

#### ACTION 3 (OPTIONEEL): GOOGLE SHEETS - UPDATE ROW

**Deze step logt wanneer email verstuurd is**

1. Search app: "Google Sheets"
2. Event: "Update Spreadsheet Row"
3. Klik "Continue"
4. Already connected (use existing)
5. Configure:
   - Drive: "My Google Drive"
   - Spreadsheet: "Carerix Weekly Reminder - Test"
   - Worksheet: "Sheet1"
   - Row: (Select row ID from Step 1 - Sheets lookup)
   - Timestamp: (Click "+" → Insert "Date/Time" → Today's date & time)

6. Klik "Test step" → Check Google Sheet, kolom "Timestamp" updated
7. Klik "Continue"

---

#### PUBLISH ZAP

1. Naam je Zap: "Carerix Weekly Reminder - Test (Warts)"
2. Klik "Publish Zap"
3. Toggle ON (zap is now live)

---

## DIRECT TESTEN (MANUAL TRIGGER)

**Om direct te testen zonder te wachten:**

1. Ga naar je Zap
2. Klik "Test" (rechterbovenhoek) of "Run" 
3. Klik "Test & Review"
4. Of: Klik op de 3 dots (...) → "Run Zap"
5. Email wordt direct verstuurd naar warts@recruitin.nl

**Check:**
- Email ontvangen door Warts? ✅
- Juiste data (12 kandidaten, 5 stale)? ✅
- Timestamp in Google Sheet geupdate? ✅

---

## PRODUCTION SETUP (NA SUCCESVOLLE TEST)

### Voor live wekelijkse vrijdag runs:

1. Open je Zap
2. Edit Trigger (Schedule)
3. Change:
   - Time of Day: blijft "09:00"
   - Day(s): Selecteer ALLEEN "Friday"
4. Save changes

### Voor 8 recruiters:

1. Open Google Sheet
2. Add 7 meer recruiters (nieuwe rows):
   ```
   | Recruiter Name | Email           | Openstaande | >7 dagen | Status |
   |----------------|-----------------|-------------|----------|--------|
   | Warts          | warts@...       | 12          | 5        | Active |
   | [Naam 2]       | [email]         | [X]         | [X]      | Active |
   | [Naam 3]       | [email]         | [X]         | [X]      | Active |
   ... etc voor 8 total
   ```

3. Zapier zap blijft hetzelfde!
   - Het stuurt automatisch email naar ALLE rows waar Status = "Active"
   - Free tier Zapier: Max 100 tasks/maand = 8 emails × 4 vrijdagen = 32 tasks ✅

---

## TROUBLESHOOTING

### Email niet ontvangen?
- Check spam folder Warts
- Check Zapier "Task History" → error messages?
- Check Gmail sending limits (2000/dag Workspace = no problem)
- Check Google Sheet: Status = "Active"?

### Wrong data in email?
- Check Google Sheet: Data correct?
- Check Zapier mapping: {{placeholders}} matched to correct columns?
- Re-test Sheets lookup step

### Zap niet firing op vrijdag?
- Check Zap is ON (toggle)
- Check Schedule trigger: Day = "Friday"?
- Check timezone: "Europe/Amsterdam"?
- Check Zapier Task History for failures

### Free tier limit exceeded?
- Upgrade to Zapier Starter (€29/maand) voor 750 tasks
- Of reduce to bi-weekly (elke 2e vrijdag)

---

## KOSTEN TRACKING

**Free Tier Zapier:**
- 100 tasks/maand included
- 1 recruiter × 4 vrijdagen = 4 tasks/maand ✅
- 8 recruiters × 4 vrijdagen = 32 tasks/maand ✅
- Still within free tier!

**Paid needed if:**
- >25 recruiters (100 tasks)
- Daily reminders (8 × 30 = 240 tasks)
- Then: Upgrade to Starter €29/maand

---

## NEXT STEPS NA TEST

1. ✅ Test email verstuurd naar Warts
2. ⏳ Feedback van Warts verzamelen:
   - Email ontvangen?
   - Tone/content OK?
   - Data relevant?
3. ⏳ Iterate email template if needed
4. ⏳ Update Google Sheet met echte Carerix data (donderdag)
5. ⏳ Schakel naar production (alleen vrijdag trigger)
6. ⏳ Add 7 andere recruiters volgende week

---

## SUPPORT

**Zapier docs:**
- Schedule: https://zapier.com/apps/schedule/integrations
- Gmail: https://zapier.com/apps/gmail/integrations
- Sheets: https://zapier.com/apps/google-sheets/integrations

**Need help?**
- Zapier support chat (free tier included!)
- Of: Stuur screenshot van error naar mij

---

✅ KLAAR VOOR SETUP!
Time needed: 20-30 minuten
