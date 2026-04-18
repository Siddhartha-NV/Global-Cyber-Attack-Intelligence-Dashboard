# GLOBAL CYBER ATTACK INTELLIGENCE DASHBOARD
## Complete Tableau Desktop Setup Guide

---

## STEP 1 — CONNECT TO DATA

1. Open **Tableau Desktop**
2. Click **"Connect to Data"** → **Microsoft Excel** or **Text file (CSV)**
3. Select: `cyber_attack_dataset.xlsx`  *(or .csv)*
4. Drag **Sheet1** to the canvas → Click **"Update Now"** to preview

---

## STEP 2 — DATA SOURCE CONFIGURATION

In the Data Source tab, verify these field types:

| Field                 | Type         | Notes                        |
|-----------------------|--------------|------------------------------|
| Attack_ID             | String       |                              |
| Year                  | Integer      | Convert to Discrete Dimension|
| Month                 | Integer      | Convert to Discrete Dimension|
| Country               | Geographic   | Set as Country/Region        |
| ISO_Code              | String       |                              |
| Region                | String       |                              |
| Attack_Type           | String       |                              |
| Target_Industry       | String       |                              |
| Severity_Level        | String       |                              |
| Financial_Loss_USD_K  | Float/Number | Measure                      |
| Affected_Systems      | Integer      | Measure                      |
| Data_Records_Lost     | Integer      | Measure                      |
| Attack_Duration_Hrs   | Float        | Measure                      |
| Attack_Vector         | String       |                              |
| Patch_Status          | String       |                              |
| Severity_Score        | Integer      | Measure (for sorting)        |

**Right-click "Year" → Change Data Type → Number (Whole) → Convert to Discrete**

---

## STEP 3 — CREATE CALCULATED FIELDS

Go to **Analysis → Create Calculated Field** for each:

### 3.1 Financial Loss in Millions
```
Name: Financial Loss ($M)
Formula: SUM([Financial Loss Usd K]) / 1000
```

### 3.2 Attack Count
```
Name: Attack Count
Formula: COUNT([Attack Id])
```

### 3.3 Severity Rank (for ordering)
```
Name: Severity Order
Formula:
IF [Severity Level] = "Critical" THEN 1
ELSEIF [Severity Level] = "High" THEN 2
ELSEIF [Severity Level] = "Medium" THEN 3
ELSE 4
END
```

### 3.4 Critical Attack Flag
```
Name: Is Critical
Formula: IF [Severity Level] = "Critical" THEN 1 ELSE 0 END
```

### 3.5 Loss Category
```
Name: Loss Category
Formula:
IF [Financial Loss Usd K] >= 10000 THEN "Very High (>$10M)"
ELSEIF [Financial Loss Usd K] >= 1000 THEN "High ($1M–$10M)"
ELSEIF [Financial Loss Usd K] >= 100 THEN "Medium ($100K–$1M)"
ELSE "Low (<$100K)"
END
```

---

## STEP 4 — BUILD EACH WORKSHEET

### SHEET 1 — Global Attack Map

1. Double-click **Country** → Tableau auto-creates a map
2. Drag **Attack Count** → Size (Marks card)
3. Drag **Attack Count** → Color (Marks card)
4. Drag **Severity Level** → Tooltip
5. Drag **Financial Loss ($M)** → Tooltip
6. Edit Colors: Use **Red-Gold sequential palette**
7. Add **Country** label to Tooltip
8. Title: `"Global Cyber Attack Distribution"`
9. Mark type: **Filled Map** or **Circle Map** (your choice)

---

### SHEET 2 — Yearly Attack Trends (Dual Axis)

1. Drag **Year** → Columns
2. Drag **Attack Count** → Rows
3. Right-click Y-axis → **Add Reference Line** (optional)
4. Drag **Financial Loss ($M)** → Rows (second pill)
5. Right-click second measure → **Dual Axis**
6. Right-click right axis → **Synchronize Axis**
7. Change first mark type → **Bar**
8. Change second mark type → **Line + Circle**
9. Color bars: `#00D4FF` | Color line: `#FF4444`
10. Title: `"Yearly Cyber Attack Trends & Financial Impact"`

---

### SHEET 3 — Attack Type Distribution

1. Drag **Attack Type** → Rows
2. Drag **Attack Count** → Columns
3. Sort: Descending by Attack Count
4. Mark type: **Bar**
5. Drag **Attack Type** → Color
6. Add **Attack Count** labels → Show Mark Labels
7. Title: `"Attack Type Distribution"`

---

### SHEET 4 — Targeted Industries Analysis

1. Drag **Target Industry** → Rows
2. Drag **Attack Count** → Columns
3. Drag **Financial Loss ($M)** → Color
4. Sort by Attack Count descending
5. Mark type: **Bar**
6. Title: `"Most Targeted Industries"`

---

### SHEET 5 — Severity Heatmap

1. Drag **Target Industry** → Rows
2. Drag **Severity Level** → Columns
3. Drag **Attack Count** → Color (Marks card)
4. Drag **Attack Count** → Label (Marks card)
5. Mark type: **Square**
6. Sort Columns by: Critical → High → Medium → Low
   *(Right-click Severity Level → Sort → Manual)*
7. Color palette: **Red-Black diverging**, reversed
8. Title: `"Cyber Attack Severity Heatmap by Industry"`

---

### SHEET 6 — Financial Loss by Country (Treemap)

1. Mark type: **Treemap**
2. Drag **Country** → Label
3. Drag **Financial Loss ($M)** → Size
4. Drag **Financial Loss ($M)** → Color
5. Drag **Attack Count** → Tooltip
6. Color: **Orange-Gold sequential**
7. Title: `"Financial Loss by Country"`

---

### SHEET 7 — Attack Vector Breakdown

1. Mark type: **Pie**
2. Drag **Attack Vector** → Color
3. Drag **Attack Count** → Angle (Size)
4. Drag **Attack Count** → Label
5. Show % labels: Right-click → **Quick Table Calculation → Percent of Total**
6. Title: `"Attack Vectors"`

---

### SHEET 8 — Monthly Heatmap (Year × Month)

1. Drag **Year** → Rows (Discrete)
2. Drag **Month** → Columns (Discrete)
3. Drag **Attack Count** → Color
4. Mark type: **Square**
5. Drag **Attack Count** → Label
6. Color: **Temperature diverging** palette
7. Title: `"Monthly Attack Frequency Heatmap"`

---

### SHEET 9 — Patch Status Analysis

1. Drag **Patch Status** → Columns
2. Drag **Attack Count** → Rows (first bar)
3. Mark type: **Bar**
4. Color: Red = Unpatched, Orange = Partial, Green = Patched
5. Title: `"Attack Distribution by Patch Status"`

---

## STEP 5 — CREATE DASHBOARD

1. Click **New Dashboard** (at bottom tab bar)
2. Set size: **Fixed → 1600 × 1050** (or Automatic)
3. Layout: Drag sheets in this arrangement:

```
┌──────────────────────────────────────────────────────────────┐
│            TITLE  +  KPI BANNER (Text Objects)               │
├──────────────┬────────────────────────┬──────────────────────┤
│  Attack Map  │   Yearly Trends        │  Severity Donut      │
│  (Sheet 1)   │   (Sheet 2)            │  (Sheet 7 adapted)   │
├──────────────┼────────────────────────┼──────────────────────┤
│  Attack Type │   Severity Heatmap     │  Attack Vector Pie   │
│  (Sheet 3)   │   (Sheet 5)            │  (Sheet 7)           │
├──────────────┼────────────────────────┼──────────────────────┤
│  Industries  │   Monthly Heatmap      │  Patch Status        │
│  (Sheet 4)   │   (Sheet 8)            │  (Sheet 9)           │
└──────────────┴────────────────────────┴──────────────────────┘
```

---

## STEP 6 — KPI BANNER (Dashboard Objects)

1. Drag **Text** object to top of dashboard
2. For each KPI, use **Calculated Field** + Drag to a **Text** object
3. Format: Bold, large font, colored text

KPI text template:
```
Total Attacks: <SUM(Attack Count)>
Financial Loss: $<SUM(Financial Loss ($M))>M
Top Country: United States
Critical Attacks: <AVG(Is Critical * 100)>%
```

Or use individual **Worksheet KPI tiles** — create 1×1 worksheets with big numbers.

---

## STEP 7 — FILTERS & INTERACTIVITY

1. Drag **Year** to Filters shelf → Show Filter (slider)
2. Drag **Severity Level** to Filters → Show Filter (checkbox)
3. Drag **Attack Type** to Filters → Show Filter (dropdown)
4. Drag **Region** to Filters → Show Filter

To make charts interactive:
- Click a chart → Use as Filter → ✅ checked
- Now clicking any bar/slice filters all other charts

---

## STEP 8 — FORMATTING

### Dark Theme Setup:
1. **Format → Workbook** → Background: `#0D1117`
2. **Format → Shading** → `#161B22` for all sheets
3. **Format → Font** → White/Light gray `#E6EDF3`
4. **Format → Lines** → Minimal, dark gray `#21262D`
5. Title Font: Bold, 14pt, `#00D4FF` (accent color)

### Color Assignments:
```
Severity Critical  → #FF4444 (Red)
Severity High      → #FF8C00 (Orange)  
Severity Medium    → #FFD700 (Yellow)
Severity Low       → #00FF88 (Green)
Accent / Primary   → #00D4FF (Cyan)
Background         → #0D1117 (Dark)
Card/Panel         → #161B22
```

---

## STEP 9 — SAVE AND PUBLISH

1. **File → Save As** → Name: `Cyber_Attack_Intelligence_Dashboard.twbx`
2. **.twbx** format packages the data + workbook together
3. To publish to Tableau Server/Public:
   - **Server → Publish Workbook**
   - Or **Tableau Public → Save to Tableau Public**

---

## QUICK TIPS

- **Ctrl+D** — Duplicate a sheet
- **Ctrl+Z** — Undo
- Right-click axis → **Edit Axis** to rename and set range
- To fix sorting in severity: Use **Severity_Score** field (1-4)
- Use **Pages** shelf with Year for animated playback
- Add **Trend Lines**: Analysis → Trend Lines → Show Trend Lines

---

## FILES IN THIS PROJECT

| File | Description |
|------|-------------|
| `cyber_attack_dataset.csv` | Main dataset (10,000 rows) |
| `cyber_attack_dataset.xlsx` | Same dataset in Excel format (for Tableau) |
| `cyber_dashboard.py` | Python analytics + dashboard generator |
| `cyber_attack_dashboard.png` | Python-generated dashboard image |
| `cyber_attack_report.xlsx` | Summary analytics report (8 sheets) |
| `tableau_setup_guide.md` | This guide |

---

*Global Cyber Attack Intelligence Dashboard | 2015–2024 | 10,000 Records*
