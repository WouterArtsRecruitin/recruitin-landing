# HISTORICAL TRACKING SETUP (Optional - Phase 2)

## Google Sheet Tab 2: "History"

**Purpose:** Track weekly snapshots for trend analysis

**Columns:**
```
Week | Date | Total Kandidaten | Total Matches | Total Placements | Team Success % | Team Time-to-Hire | Pipeline Nieuw % | Pipeline Health Score
```

**How to populate:**

### OPTION A: Manual (Every Friday after reminders sent)
```
1. Copy totals from Sheet1
2. Paste as new row in History sheet
3. Takes 2 min
```

### OPTION B: Automated (Script addition)

Add to `management_dashboard.py`:

```python
def save_to_history(self, metrics: Dict):
    """Save weekly snapshot to History sheet."""
    week_num = datetime.now().isocalendar()[1]
    date_str = datetime.now().strftime('%Y-%m-%d')
    
    row_data = [[
        week_num,
        date_str,
        metrics['total_nieuwe_kandidaten'],
        metrics['total_matches_gemaakt'],
        metrics['total_matches_hired'],
        metrics['team_success_ratio'],
        metrics['team_time_to_hire'],
        metrics['nieuw_pct'],
        metrics['team_pipeline_health'],
    ]]
    
    self.sheets_service.spreadsheets().values().append(
        spreadsheetId=CONFIG['SHEET_ID'],
        range=f"{CONFIG['SHEET_HISTORY']}!A:I",
        valueInputOption='RAW',
        body={'values': row_data}
    ).execute()
    
    logger.info("Saved weekly snapshot to History")
```

### OPTION C: Google Sheets Formula (Auto-calculate trends)

In management email template, replace placeholders:

```
Week-over-week formulas:
- {{KandidatenTrend}}: =IF(B2>B3, CONCATENATE("+", B2-B3, " (+", ROUND((B2-B3)/B3*100, 1), "%)"), ...)
- {{MatchesTrend}}: Similar formula for matches column
- {{PlacementsTrend}}: Similar for placements
```

**Benefits:**
- ✅ Real trend tracking (not placeholder)
- ✅ Management sees actual week-over-week changes
- ✅ Identify patterns (declining performance, seasonal trends)
- ✅ Data-driven team meetings
