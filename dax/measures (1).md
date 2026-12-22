# DAX measures

All measures live in a table called `_Measures`. Tables loaded from `data/`: `pb_trend`, `pb_treatment`, `pb_unmet`, `pb_reasons`, `pb_prevalence`, `ng_compare`, `ng_facts`. There are no relationships between them: each table answers a separate question.

Format notes: set every measure that returns a share to **Percentage, 1 decimal**. Set `NG Value` to **Decimal number, 1 decimal**. The `Tile` and `Gap` measures return text.

## Page 1: One in five

```DAX
Trend Est = DIVIDE(AVERAGE(pb_trend[estimate]), 100)
```
```DAX
Trend Margin = DIVIDE(AVERAGE(pb_trend[margin]), 100)
```
```DAX
Trend Upper = [Trend Est] + [Trend Margin]
```
```DAX
Trend Lower = [Trend Est] - [Trend Margin]
```
```DAX
Any Mental Illness 2025 =
DIVIDE(CALCULATE(AVERAGE(pb_trend[estimate]), pb_trend[measure] = "Any mental illness (adults)", pb_trend[group] = "All", pb_trend[year] = 2025), 100)
```
```DAX
Serious Mental Illness 2025 =
DIVIDE(CALCULATE(AVERAGE(pb_trend[estimate]), pb_trend[measure] = "Serious mental illness (adults)", pb_trend[group] = "All", pb_trend[year] = 2025), 100)
```
```DAX
Tile SMI Adults =
VAR a = CALCULATE(AVERAGE(pb_trend[estimate]), pb_trend[measure] = "Serious mental illness (adults)", pb_trend[group] = "All", pb_trend[year] = 2021)
VAR b = CALCULATE(AVERAGE(pb_trend[estimate]), pb_trend[measure] = "Serious mental illness (adults)", pb_trend[group] = "All", pb_trend[year] = 2025)
RETURN FORMAT(a, "0.0") & "%  →  " & FORMAT(b, "0.0") & "%"
```
```DAX
Tile SMI Young Adults =
VAR a = CALCULATE(AVERAGE(pb_trend[estimate]), pb_trend[measure] = "Serious mental illness (adults)", pb_trend[group] = "Ages 18-25", pb_trend[year] = 2021)
VAR b = CALCULATE(AVERAGE(pb_trend[estimate]), pb_trend[measure] = "Serious mental illness (adults)", pb_trend[group] = "Ages 18-25", pb_trend[year] = 2025)
RETURN FORMAT(a, "0.0") & "%  →  " & FORMAT(b, "0.0") & "%"
```
```DAX
Tile Teen Depression =
VAR a = CALCULATE(AVERAGE(pb_trend[estimate]), pb_trend[measure] = "Major depressive episode (ages 12-17)", pb_trend[group] = "All", pb_trend[year] = 2021)
VAR b = CALCULATE(AVERAGE(pb_trend[estimate]), pb_trend[measure] = "Major depressive episode (ages 12-17)", pb_trend[group] = "All", pb_trend[year] = 2025)
RETURN FORMAT(a, "0.0") & "%  →  " & FORMAT(b, "0.0") & "%"
```

## Page 2: Who gets help

`REMOVEFILTERS(pb_treatment[group])` stops the group dropdown from blanking the headline cards. Without it, the slicer filters out the rows these measures look for.

```DAX
Treated Any Illness =
DIVIDE(CALCULATE(AVERAGE(pb_treatment[pct_treated]), REMOVEFILTERS(pb_treatment[group]), pb_treatment[illness_level] = "Any mental illness", pb_treatment[category] = "All adults"), 100)
```
```DAX
Treated Serious Illness =
DIVIDE(CALCULATE(AVERAGE(pb_treatment[pct_treated]), REMOVEFILTERS(pb_treatment[group]), pb_treatment[illness_level] = "Serious mental illness", pb_treatment[category] = "All adults"), 100)
```
```DAX
Treated No Coverage =
DIVIDE(CALCULATE(AVERAGE(pb_treatment[pct_treated]), REMOVEFILTERS(pb_treatment[group]), pb_treatment[illness_level] = "Any mental illness", pb_treatment[category] = "No Coverage"), 100)
```
```DAX
Treated Est = DIVIDE(AVERAGE(pb_treatment[pct_treated]), 100)
```
```DAX
Treated Margin = DIVIDE(AVERAGE(pb_treatment[margin]), 100)
```
```DAX
Gap Coverage =
VAR a = CALCULATE(AVERAGE(pb_treatment[pct_treated]), REMOVEFILTERS(pb_treatment[group]), pb_treatment[illness_level] = "Serious mental illness", pb_treatment[category] = "No Coverage")
VAR b = CALCULATE(AVERAGE(pb_treatment[pct_treated]), REMOVEFILTERS(pb_treatment[group]), pb_treatment[illness_level] = "Serious mental illness", pb_treatment[category] = "Private")
RETURN FORMAT(a, "0.0") & "%  vs  " & FORMAT(b, "0.0") & "%"
```
```DAX
Gap Education =
VAR a = CALCULATE(AVERAGE(pb_treatment[pct_treated]), REMOVEFILTERS(pb_treatment[group]), pb_treatment[illness_level] = "Any mental illness", pb_treatment[category] = "< High School")
VAR b = CALCULATE(AVERAGE(pb_treatment[pct_treated]), REMOVEFILTERS(pb_treatment[group]), pb_treatment[illness_level] = "Any mental illness", pb_treatment[category] = "College Graduate")
RETURN FORMAT(a, "0.0") & "%  vs  " & FORMAT(b, "0.0") & "%"
```
```DAX
Gap Race =
VAR a = CALCULATE(AVERAGE(pb_treatment[pct_treated]), REMOVEFILTERS(pb_treatment[group]), pb_treatment[illness_level] = "Any mental illness", pb_treatment[category] = "Black or African American")
VAR b = CALCULATE(AVERAGE(pb_treatment[pct_treated]), REMOVEFILTERS(pb_treatment[group]), pb_treatment[illness_level] = "Any mental illness", pb_treatment[category] = "White")
RETURN FORMAT(a, "0.0") & "%  vs  " & FORMAT(b, "0.0") & "%"
```

## Page 3: Why people don't get help

The reason measures search for a phrase in the reason text, so they do not depend on its exact wording.

```DAX
Reason Est = DIVIDE(AVERAGE(pb_reasons[pct]), 100)
```
```DAX
Reason Margin = DIVIDE(AVERAGE(pb_reasons[margin]), 100)
```
```DAX
Reason Handle Alone =
DIVIDE(CALCULATE(AVERAGE(pb_reasons[pct]), FILTER(ALL(pb_reasons), SEARCH("Able to Handle", pb_reasons[reason], 1, 0) > 0 && pb_reasons[population] = "Adults with any mental illness")), 100)
```
```DAX
Reason Cost =
DIVIDE(CALCULATE(AVERAGE(pb_reasons[pct]), FILTER(ALL(pb_reasons), SEARCH("Cost Too Much", pb_reasons[reason], 1, 0) > 0 && pb_reasons[population] = "Adults with any mental illness")), 100)
```
```DAX
Reason Dont Know Where =
DIVIDE(CALCULATE(AVERAGE(pb_reasons[pct]), FILTER(ALL(pb_reasons), SEARCH("Know How or Where", pb_reasons[reason], 1, 0) > 0 && pb_reasons[population] = "Adults with any mental illness")), 100)
```
```DAX
Unmet Any =
DIVIDE(CALCULATE(AVERAGE(pb_unmet[pct]), pb_unmet[population] = "Adults with any mental illness", pb_unmet[measure] = "Any Perceived Unmet Need"), 100)
```
```DAX
Unmet Serious =
DIVIDE(CALCULATE(AVERAGE(pb_unmet[pct]), pb_unmet[population] = "Adults with serious mental illness", pb_unmet[measure] = "Any Perceived Unmet Need"), 100)
```
```DAX
Never Sought Serious =
DIVIDE(CALCULATE(AVERAGE(pb_unmet[pct]), pb_unmet[population] = "Adults with serious mental illness", pb_unmet[measure] = "Did Not Seek Treatment but Thought Should Get Treatment"), 100)
```

### Short labels for the reasons chart (Power Query)

Home → Transform data → select `pb_reasons` → Add Column → Custom Column, name `reason_short`:

```
if Text.Contains([reason], "Able to Handle") then "Thought they should handle it on their own"
else if Text.Contains([reason], "Could Not Find Treatment") then "Could not find a program or professional they wanted"
else if Text.Contains([reason], "Would Not Pay Enough") then "Insurance would not pay enough"
else if Text.Contains([reason], "Did Not Have Health Insurance Coverage") then "No insurance coverage for mental health care"
else if Text.Contains([reason], "Know How or Where") then "Did not know how or where to get help"
else [reason]
```

## Page 4: Beyond the US

```DAX
NG Value = AVERAGE(ng_compare[value])
```

Both charts on this page filter `ng_compare[indicator]`. When loading `ng_facts` and `ng_compare`, use "Use First Row as Headers" in Power Query if the columns load as Column1, Column2, and so on.
