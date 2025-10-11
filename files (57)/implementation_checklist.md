# CARERIX REMINDER - IMPLEMENTATION CHECKLIST
## Test Version: Single Recruiter (Warts)

---

## 📋 PRE-FLIGHT CHECKLIST

### ✅ ACCOUNTS & ACCESS
- [ ] Zapier account (free tier OK): https://zapier.com/sign-up
- [ ] Gmail artsrecruitin@gmail.com accessible
- [ ] Google Sheets access
- [ ] Warts email confirmed: warts@recruitin.nl

---

## 🚀 SETUP CHECKLIST (30 MIN)

### STEP 1: GOOGLE SHEET (10 min)
- [ ] Ga naar: https://sheets.google.com
- [ ] Create new sheet: "Carerix Weekly Reminder - Test"
- [ ] Copy data from carerix_reminder_test.csv (zie bestand)
- [ ] Of manual entry:
  ```
  Row 1 (headers): Recruiter Name | Email | Openstaande Kandidaten | Kandidaten >7 dagen | Last Update | Status | Timestamp
  Row 2 (data):    Warts           | warts@recruitin.nl | 12 | 5 | 2025-10-09 | Active | [empty]
  ```
- [ ] Share sheet met artsrecruitin@gmail.com (edit rights)
- [ ] Copy Sheet URL/ID: __________________________

---

### STEP 2: ZAPIER ZAP (15 min)
- [ ] Login Zapier: https://zapier.com
- [ ] Create new Zap
- [ ] **Trigger:** Schedule by Zapier
  - [ ] Event: Every Day
  - [ ] Time: 09:00
  - [ ] Timezone: Europe/Amsterdam
  - [ ] Test trigger ✅
- [ ] **Action 1:** Google Sheets - Lookup Row
  - [ ] Connect Google account
  - [ ] Select Sheet: "Carerix Weekly Reminder - Test"
  - [ ] Lookup Column: Status
  - [ ] Lookup Value: Active
  - [ ] Test step → Shows Warts data ✅
- [ ] **Action 2:** Gmail - Send Email
  - [ ] Connect artsrecruitin@gmail.com
  - [ ] To: {{Email}} from Sheets
  - [ ] Subject: 🗓️ Vrijdag Check: Update je Carerix kandidaten
  - [ ] Body: Copy from email_template_plain.txt (met {{placeholders}})
  - [ ] Map placeholders:
    - [ ] {{Recruiter Name}} → Sheets "Recruiter Name"
    - [ ] {{Openstaande Kandidaten}} → Sheets "Openstaande Kandidaten"
    - [ ] {{Kandidaten >7 dagen}} → Sheets "Kandidaten >7 dagen"
  - [ ] Test step → Email verstuurd! ✅
- [ ] **Action 3 (Optional):** Google Sheets - Update Row
  - [ ] Update Timestamp column
  - [ ] Test step ✅
- [ ] Publish Zap
- [ ] Toggle ON

---

### STEP 3: IMMEDIATE TEST (5 min)
- [ ] Zapier: Click "Run Zap" (manual trigger)
- [ ] Email verstuurd naar warts@recruitin.nl
- [ ] Check inbox Warts (of spam)
- [ ] Email content correct?
- [ ] Google Sheet Timestamp updated?

**Test result:** ✅ Success / ❌ Issues: ___________________

---

## 📧 POST-TEST CHECKLIST

### FEEDBACK GATHERING (Within 24h)
- [ ] Contact Warts: Email ontvangen?
- [ ] Email leesbaar? (formaat OK?)
- [ ] Tone/content passend?
- [ ] Data relevant? (12 kandidaten, 5 stale)
- [ ] Call-to-action duidelijk?
- [ ] Vragen/verbeterpunten: ___________________

---

### ITERATION (If needed)
- [ ] Update email template based on feedback
- [ ] Adjust subject line if needed
- [ ] Change timing? (09:00 → 14:00?)
- [ ] Different day? (vrijdag → donderdag?)
- [ ] Re-test updated version

---

## 🔄 PRODUCTION READINESS

### VOOR VRIJDAG GO-LIVE
- [ ] Test succesvol
- [ ] Feedback positief
- [ ] Zapier Trigger: Change to "Friday only"
  - [ ] Edit Schedule trigger
  - [ ] Day(s): Select "Friday"
  - [ ] Save
- [ ] Google Sheet: Echte data invullen (donderdag 17:00)
  - [ ] Export Carerix
  - [ ] Update numbers
- [ ] Confirm Zap is ON

---

### WEEK 1 MONITORING (Vrijdag)
- [ ] 08:55: Final check Google Sheet data
- [ ] 09:00: Zap fires automatically
- [ ] 09:05: Check Zapier Task History → Success?
- [ ] 09:10: Confirm with Warts: Email ontvangen?
- [ ] End of day: Track - Did Warts update Carerix?

---

### SCALING TO 8 RECRUITERS (Week 2-3)

**Stap 1: Data verzamelen**
- [ ] Names + emails van 7 andere recruiters
- [ ] Carerix data per recruiter

**Stap 2: Google Sheet uitbreiden**
- [ ] Add 7 rows (total 8 recruiters)
- [ ] Fill all data
- [ ] All Status = "Active"

**Stap 3: Test**
- [ ] Manual trigger Zapier
- [ ] 8 emails verstuurd? ✅
- [ ] All received correctly?

**Stap 4: Production**
- [ ] Let run vrijdag 09:00
- [ ] Monitor Task History
- [ ] Track: Hoeveel recruiters updaten Carerix?

---

## 📊 TRACKING METRICS

### WEEK 1-4 (Test phase)
| Week | Email Sent | Email Opened | Carerix Updated | Update Rate |
|------|------------|--------------|-----------------|-------------|
| 1    | ✅         | ?            | ?               | ?%          |
| 2    | ?          | ?            | ?               | ?%          |
| 3    | ?          | ?            | ?               | ?%          |
| 4    | ?          | ?            | ?               | ?%          |

**Target:** >70% update rate

---

## 🔧 TROUBLESHOOTING GUIDE

### Email niet ontvangen
1. [ ] Check spam folder
2. [ ] Check Zapier Task History → errors?
3. [ ] Check Gmail sending limits (Workspace = 2000/dag)
4. [ ] Check Google Sheet: Email typo?

### Wrong data
1. [ ] Check Google Sheet: Data correct?
2. [ ] Check Zapier: Placeholders mapped correct?
3. [ ] Re-test Sheets lookup

### Zap niet firing
1. [ ] Zap toggle ON?
2. [ ] Schedule correct? (Friday, 09:00, Europe/Amsterdam)
3. [ ] Check Task History: last run time?

---

## 💰 COST TRACKING

**Setup (Eenmalig):**
- Development time: 2-3 uur
- Cost: €150-225 (or free if you DIY)

**Monthly Recurring:**
- Zapier Free: €0 (1 recruiter × 4 = 4 tasks)
- Gmail: €0 (Workspace active)
- **Total: €0/maand** ✅

**Scaling to 8 recruiters:**
- Zapier Free: €0 (8 × 4 = 32 tasks < 100 limit) ✅
- Still free!

**When to upgrade Zapier:**
- >25 recruiters (>100 tasks/maand)
- Daily reminders (>100 tasks)
- Then: Starter €29/maand

---

## 📅 TIMELINE OVERVIEW

**Today (Setup):**
- 10:00-10:30: Google Sheet + Zapier setup
- 10:30-10:35: Manual test trigger
- 10:35-11:00: Feedback & iterate

**This Friday (First auto-run):**
- 09:00: Automatic send to Warts
- 09:05: Monitor & confirm

**Next Week:**
- Monday: Gather feedback
- Thursday 17:00: Update Sheet with real data
- Friday 09:00: Second auto-run

**Week 3:**
- Add 7 other recruiters
- Scale to full team

---

## ✅ SUCCESS CRITERIA

**Test phase successful if:**
- [ ] Email delivered to Warts ✅
- [ ] Email readable & professional ✅
- [ ] Warts confirms useful ✅
- [ ] No technical issues ✅
- [ ] Zap runs automatically Friday ✅

**Production ready if:**
- [ ] 2-3 successful Friday runs ✅
- [ ] >70% update rate ✅
- [ ] Positive recruiter feedback ✅
- [ ] Stable automation (no failures) ✅

---

## 🎯 NEXT PHASE: API AUTOMATION

**Target: Week 6-8**
- [ ] Request Carerix API documentation
- [ ] Get API credentials
- [ ] Test API endpoints
- [ ] Build Zapier → Carerix integration
- [ ] Eliminate manual export
- [ ] Real-time data updates

**ROI:** 1 uur/maand saved (manual export eliminated)

---

## 📞 SUPPORT

**Issues? Contact:**
- Zapier support: https://zapier.com/app/get-help
- Gmail/Workspace: https://support.google.com
- Technical help: [Your contact]

**Documentation:**
- Setup guide: zapier_setup_guide.md
- Email template: email_template_plain.txt
- This checklist: implementation_checklist.md

---

✅ **STATUS:** Ready for execution
⏰ **ETA:** 30 minutes to first test email
🎯 **Goal:** Email to Warts today, production Friday
