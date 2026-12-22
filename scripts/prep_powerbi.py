import csv, collections

rows = list(csv.DictReader(open("nsduh_tidy.csv", encoding="utf-8")))
for r in rows:
    r["year"] = int(r["year"])
    r["est"] = float(r["estimate"]) if r["estimate"] != "" else None
    r["se"] = float(r["std_error"]) if r["std_error"] != "" else None
    r["row_label"] = r["row_label"].replace("\u2011", "-")
    r["group"] = r["group"].title()
T = collections.defaultdict(list)
for r in rows: T[r["table"]].append(r)

def margin(r): return round(1.96 * r["se"], 1) if r["se"] else ""
def write(name, header, data):
    with open(name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(data)
    print(f"{name}: {len(data)} rows")

# 1. trends
meas = {"9.56B": "Any mental illness (adults)", "9.57B": "Serious mental illness (adults)",
        "9.73B": "Major depressive episode (adults)", "9.88B": "Major depressive episode (ages 12-17)"}
keep = {"TOTAL": "All", "18-25": "Ages 18-25", "26 or Older": "Ages 26+"}
data = []
for tid, name in meas.items():
    for r in T[tid]:
        lab = keep.get(r["row_label"] if r["row_label"].upper() != "TOTAL" else "TOTAL")
        if lab and r["est"] is not None and (lab == "All" or tid in ("9.56B", "9.57B")):
            data.append([name, lab, r["year"], r["est"], margin(r), r["flag"]])
write("pb_trend.csv", ["measure", "group", "year", "estimate", "margin", "sig_vs_2025"], data)

# 2. treatment rates 2025
data = []
for tid, src in (("6.21B", "Who they are"), ("6.26B", "Where they live and coverage")):
    for r in T[tid]:
        if r["year"] == 2025 and r["est"] is not None and r["column_label"] in ("Any Mental Illness", "Serious Mental Illness"):
            level = "Any mental illness" if r["column_label"] == "Any Mental Illness" else "Serious mental illness"
            cat = "All adults" if r["row_label"].upper() == "TOTAL" else r["row_label"]
            grp = "Sex" if cat in ("Male", "Female") else (r["group"] or "Overall")
            data.append([level, src, grp, cat, r["est"], margin(r)])
write("pb_treatment.csv", ["illness_level", "topic", "group", "category", "pct_treated", "margin"], data)

# 3. unmet need (totals)
data = []
for tid, pop in (("6.33B", "Adults with any mental illness"), ("6.34B", "Adults with serious mental illness")):
    for r in T[tid]:
        if r["year"] == 2025 and r["row_label"].upper() == "TOTAL" and r["est"] is not None:
            data.append([pop, r["column_label"], r["est"], margin(r)])
write("pb_unmet.csv", ["population", "measure", "pct", "margin"], data)

# 4. reasons for not getting treatment
data = []
for tid, pop in (("6.39B", "Adults with any mental illness"), ("6.40B", "Adults with serious mental illness")):
    for r in T[tid]:
        if r["year"] == 2025 and r["column_label"] == "Any Perceived Unmet Need" and r["est"] is not None and r["row_label"].upper() != "TOTAL":
            data.append([pop, r["row_label"], r["est"], margin(r)])
write("pb_reasons.csv", ["population", "reason", "pct", "margin"], data)

# 5. prevalence by group (adults 18+)
data = []
for r in T["6.3B"]:
    if r["year"] == 2025 and r["column_label"] == "Aged 18+" and r["est"] is not None:
        cat = "All adults" if r["row_label"].upper() == "TOTAL" else r["row_label"]
        grp = "Sex" if cat in ("Male", "Female") else (r["group"] or "Overall")
        data.append([grp, cat, r["est"], margin(r)])
write("pb_prevalence.csv", ["group", "category", "pct_any_mental_illness", "margin"], data)

print("\nPopulation check (titles):")
for tid in ("6.33B", "6.34B", "6.39B", "6.40B"):
    if T[tid]: print(tid, "|", T[tid][0]["title"][:105])