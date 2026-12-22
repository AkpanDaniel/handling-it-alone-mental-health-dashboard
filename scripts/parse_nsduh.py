import csv, os, re
from html.parser import HTMLParser

FOLDER = r"C:\Users\USER\Downloads\2025-nsduh-detailed-tables\2025-nsduh-detailed-tables"
TABLES = ["9.56B", "9.57B", "9.58B", "9.59B", "9.60B", "9.61B", "9.73B", "9.88B",
          "6.3B", "6.4B", "6.5B", "6.21B", "6.26B", "6.33B", "6.34B", "6.39B", "6.40B", "7.6B"]

class Text(HTMLParser):
    BLOCK = {"p", "tr", "br", "div", "caption", "h1", "h2", "h3", "h4", "table", "li"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self.skip = [], 0
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"): self.skip += 1
        if tag in self.BLOCK: self.parts.append("\n")
        elif tag in ("td", "th"): self.parts.append(" | ")
    def handle_endtag(self, tag):
        if tag in ("script", "style"): self.skip -= 1
    def handle_data(self, data):
        if not self.skip: self.parts.append(data.replace("\xa0", " "))

def clean_lines(path):
    with open(path, "rb") as f:
        raw = f.read().decode("utf-8", errors="replace")
    p = Text(); p.feed(raw)
    txt = re.sub(r"[ \t]+", " ", "".join(p.parts))
    return [l.strip(" |") for l in txt.splitlines() if l.strip(" |")]

START = re.compile(r"^\s*Table\s+(\d+\.\d+[A-Z]?)\b")
YEAR = re.compile(r"^\(?((?:19|20)\d\d)\)?$")
MISSING = re.compile(r"^[\u2010-\u2015\-]{1,3}$|^\*+$|^#$")
NUM = re.compile(r"^([<>]?[0-9][0-9,]*(?:\.[0-9]+)?)([a-z]?)$")

def is_value(s):
    return bool(MISSING.match(s)) or (bool(NUM.match(s)) and not YEAR.match(s))

def strip_fn(s):
    return re.sub(r"(?<=[A-Za-z])\d+(?:,\d+)*$", "", s).strip()

def get_table_lines(lines, tid):
    s = next((i for i, l in enumerate(lines) if (m := START.match(l)) and m.group(1) == tid), None)
    if s is None: return None
    e = next((i for i in range(s + 1, len(lines)) if START.match(lines[i])), len(lines))
    return lines[s:e]

def parse_table(tl):
    title = tl[0]
    body = tl[1:]
    first_val = next((i for i, l in enumerate(body) if is_value(l)), None)
    if first_val is None or first_val < 1: return title, [], [], []
    header = body[:first_val - 1]
    cols, label = [], ""
    for h in header[1:]:
        ym = YEAR.match(h)
        if ym:
            cols.append((label, int(ym.group(1))))
        else:
            label = strip_fn(h)
    n = len(cols)
    rows, group, pend, vals = [], "", None, []
    def emit():
        if pend is not None and vals:
            if len(vals) == n:
                rows.append((group, pend, list(vals)))
            else:
                bad.append((pend, len(vals)))
    bad = []
    for l in body[first_val - 1:]:
        if is_value(l):
            vals.append(l)
        else:
            emit(); vals = []
            if l.isupper() and l != "TOTAL" and len(l) > 3: group = l
            pend = strip_fn(l)
    emit()
    return title, cols, rows, bad

def split_val(v):
    if MISSING.match(v): return None, ""
    m = NUM.match(v)
    return float(m.group(1).replace(",", "").lstrip("<>")), m.group(2)

def load(sect, kind):
    fn = next((f for f in os.listdir(FOLDER) if re.search(rf"sect{sect}{kind}", f, re.I)), None)
    return clean_lines(os.path.join(FOLDER, fn)) if fn else None

pe_cache, se_cache, out, log = {}, {}, [], []
ok_tables, se_tables = [], []
for tid in TABLES:
    sect = tid.split(".")[0]
    if sect not in pe_cache:
        pe_cache[sect], se_cache[sect] = load(sect, "pe"), load(sect, "se")
    tl = get_table_lines(pe_cache[sect], tid) if pe_cache[sect] else None
    if not tl:
        log.append(f"{tid}: NOT FOUND"); continue
    title, cols, rows, bad = parse_table(tl)
    se_map = {}
    if se_cache[sect]:
        stl = get_table_lines(se_cache[sect], tid[:-1] + "D" if tid.endswith("B") else tid)
        if stl:
            _, scols, srows, _ = parse_table(stl)
            for g, lab, vs in srows:
                for (cl, yr), v in zip(scols, vs):
                    se_map[(g, lab, cl, yr)] = split_val(v)[0]
    for g, lab, vs in rows:
        for (cl, yr), v in zip(cols, vs):
            est, flag = split_val(v)
            se = se_map.get((g, lab, cl, yr))
            out.append([tid, title.split("–", 1)[-1].strip()[:140], g, lab, cl, yr, est, se, flag])
    ok_tables.append(tid)
    if se_map: se_tables.append(tid)
    if bad: log.append(f"{tid}: skipped {[b[0][:40] for b in bad[:2]]}")
    if not se_map: log.append(f"{tid}: no SE found")

with open("nsduh_tidy.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["table", "title", "group", "row_label", "column_label", "year", "estimate", "std_error", "flag"])
    w.writerows(out)

print(f"tables parsed: {len(ok_tables)}/{len(TABLES)} | with standard errors: {len(se_tables)}/{len(ok_tables)} | rows saved: {len(out)}")
print("\n".join(log))
for tid, what in (("9.56B", "any mental illness, expect 20.6"), ("9.57B", "serious mental illness, expect 6.9"), ("6.21B", "treatment, expect 50.9 and 67.7")):
    for r in out:
        if r[0] == tid and r[3] == "TOTAL" and r[5] == 2025:
            print(f"check {tid} TOTAL 2025 ({what}):", r[4] or "all adults", r[6])