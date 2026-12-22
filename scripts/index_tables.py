import os, re, csv
from html.parser import HTMLParser

FOLDER = r"C:\Users\USER\Downloads\2025-nsduh-detailed-tables\2025-nsduh-detailed-tables"
KEYWORDS = ("mental illness", "mental health", "depressive", "psychological distress", "treatment")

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

def plain_text(path):
    with open(path, "rb") as f:
        raw = f.read().decode("utf-8", errors="replace")
    p = Text(); p.feed(raw)
    txt = "".join(p.parts)
    return re.sub(r"[ \t]+", " ", txt)

ID = re.compile(r"Table\s+(\d+\.\d+[A-Z]?)\s*[.:]?\s*(.{5,220})")

files = sorted(f for f in os.listdir(FOLDER) if re.search(r"sect\d+pe", f, re.I))
print("section files found:", len(files))
rows, texts = [], {}
for fn in files:
    txt = plain_text(os.path.join(FOLDER, fn))
    texts[fn] = txt
    seen = set()
    for line in txt.splitlines():
        line = line.strip(" |")
        m = ID.match(line)
        if m and m.group(1) not in seen:
            seen.add(m.group(1))
            rows.append([fn, m.group(1), m.group(2).strip(" |")])
    print(f"{fn}: {len(seen)} tables")

with open("nsduh_table_index.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["file", "table", "title"]); w.writerows(rows)

print("\n--- tables about mental health or treatment (first 70) ---")
hits = [r for r in rows if any(k in r[2].lower() for k in KEYWORDS)]
for r in hits[:70]:
    print(f"{r[1]} | {r[2][:150]}")
print(f"\ntotal tables: {len(rows)} | keyword matches: {len(hits)}")

if hits:
    fn, tid = hits[0][0], hits[0][1]
    t = texts[fn]; i = t.find("Table " + tid)
    print(f"\n--- text preview of Table {tid} ---")
    print(t[i:i + 1500])
print("\nSaved nsduh_table_index.csv")