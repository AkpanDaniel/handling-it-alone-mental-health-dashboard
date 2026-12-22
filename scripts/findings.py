import csv, math, collections

rows = list(csv.DictReader(open("nsduh_tidy.csv", encoding="utf-8")))
for r in rows:
    r["year"] = int(r["year"])
    r["est"] = float(r["estimate"]) if r["estimate"] != "" else None
    r["se"] = float(r["std_error"]) if r["std_error"] != "" else None
T = collections.defaultdict(list)
for r in rows: T[r["table"]].append(r)

def cols(tid):
    seen = []
    for r in T[tid]:
        if r["column_label"] not in seen: seen.append(r["column_label"])
    return seen

def fmt(r):
    return f"{r['est']:.1f}" + (f" (±{1.96*r['se']:.1f})" if r["se"] else "")

def total_row(tid, col=None, years=None):
    out = []
    for r in T[tid]:
        if r["row_label"].upper() == "TOTAL" and (col is None or r["column_label"] == col) and r["est"] is not None:
            if years is None or r["year"] in years: out.append(r)
    return out

def extremes(tid, col, n=3, year=2025):
    pool = [r for r in T[tid] if r["column_label"] == col and r["year"] == year and r["est"] is not None
            and r["row_label"].upper() != "TOTAL" and r["se"]]
    pool.sort(key=lambda r: r["est"])
    if len(pool) < 2: print("   (not enough rows)"); return
    lo, hi = pool[:n], pool[::-1][:n]
    z = (hi[0]["est"] - lo[0]["est"]) / math.sqrt(hi[0]["se"]**2 + lo[0]["se"]**2)
    print("   highest:", "; ".join(f"{r['row_label']} {fmt(r)}" for r in hi))
    print("   lowest: ", "; ".join(f"{r['row_label']} {fmt(r)}" for r in lo))
    print(f"   top vs bottom gap {hi[0]['est']-lo[0]['est']:.1f} points, z={z:.1f} ({'real' if abs(z) > 1.96 else 'could be noise'})")

print("== COLUMN LABELS (so I can pick the right ones) ==")
for tid in ("6.3B", "6.5B", "6.33B", "6.34B", "6.39B", "6.40B", "7.6B", "9.88B"):
    if tid in T: print(f"{tid}: {cols(tid)}")

print("\n== TRENDS, TOTAL ROW, 2021-2025 (estimate, 95% margin) ==")
for tid, name in (("9.56B", "Any mental illness, adults"), ("9.57B", "Serious mental illness, adults"),
                  ("9.73B", "Major depressive episode, adults"), ("9.88B", "Major depressive episode, teens")):
    tr = sorted(total_row(tid), key=lambda r: r["year"])
    print(f"{name}: " + " | ".join(f"{r['year']} {fmt(r)}{r['flag']}" for r in tr))
for lab in ("18-25", "26 or Older"):
    for tid in ("9.56B", "9.57B"):
        tr = sorted([r for r in T[tid] if r["row_label"].replace("\u2011", "-") == lab and r["est"] is not None], key=lambda r: r["year"])
        if tr: print(f"{tid} {lab}: " + " | ".join(f"{r['year']} {fmt(r)}{r['flag']}" for r in tr))

print("\n== TREATMENT RATES 2025, by group ==")
for tid, col in (("6.21B", "Any Mental Illness"), ("6.21B", "Serious Mental Illness"), ("6.26B", "Any Mental Illness"), ("6.26B", "Serious Mental Illness")):
    if tid in T:
        tr = total_row(tid, col, {2025})
        print(f"{tid} {col}: total {fmt(tr[0]) if tr else 'n/a'}")
        extremes(tid, col)

print("\n== UNMET NEED & REASONS (2025, TOTAL / first 2025 column) ==")
for tid in ("6.33B", "6.34B"):
    tr = [r for r in total_row(tid, None, {2025})]
    print(f"{tid} total: " + " | ".join(f"{r['column_label']} {fmt(r)}" for r in tr[:4]))
for tid in ("6.39B", "6.40B"):
    if tid not in T: continue
    c0 = next((r["column_label"] for r in T[tid] if r["year"] == 2025 and r["est"] is not None), None)
    pool = sorted([r for r in T[tid] if r["column_label"] == c0 and r["year"] == 2025 and r["est"] is not None
                   and r["row_label"].upper() != "TOTAL"], key=lambda r: -r["est"])
    print(f"{tid} top reasons ({c0}): " + "; ".join(f"{r['row_label'][:55]} {fmt(r)}" for r in pool[:7]))

print("\n== PREVALENCE 2025, by group (6.3B, any mental illness) ==")
if "6.3B" in T:
    c0 = next((r["column_label"] for r in T["6.3B"] if r["year"] == 2025 and r["est"] is not None), None)
    print("column:", c0); extremes("6.3B", c0)