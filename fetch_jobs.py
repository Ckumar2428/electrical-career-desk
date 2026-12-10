import json, datetime, urllib.request, urllib.parse, xml.etree.ElementTree as ET, re

QUERIES = [
    "Diploma Electrical Junior Engineer JE recruitment official notification",
    "PGCIL BSPHCL UPPCL SSC JE RRB JE Electrical vacancy official",
    "NTPC BHEL NHPC Diploma Trainee Electrical recruitment"
]

def categorize(title):
    t = title.lower()
    if any(k in t for k in ["rrb", "railway", "alp", "technician"]): return "RAILWAY"
    if any(k in t for k in ["ssc", "cpwd", "mes", "central"]): return "SSC"
    if any(k in t for k in ["bsphcl", "uppcl", "state", "psc", "jssc", "bpsc", "wbsetcl"]): return "STATE"
    return "PSU-DIRECT"

jobs, seen = [], set()
for q in QUERIES:
    url = f"https://news.google.com/rss/search?q={urllib.parse.quote(q)}&hl=en-IN&gl=IN&ceid=IN:en"
    try:
        xml_data = urllib.request.urlopen(url, timeout=15).read()
        root = ET.fromstring(xml_data)
        for item in root.findall(".//item")[:10]:
            title = (item.findtext("title") or "").split(" - ")[0].strip()
            key = re.sub(r"\W+", "", title.lower())[:40]
            if not key or key in seen:
                continue
            seen.add(key)
            jobs.append({
                "id": f"ee_{key[:18]}",
                "cat": categorize(title),
                "tit": title,
                "pst": "Check Official Notice",
                "dt": "Check Official Portal",
                "loc": "All India / State Power",
                "sal": "Official JE Pay Scale",
                "qual": "Diploma in Electrical Engineering (2024 Eligible)",
                "exp": "Fresher / Diploma",
                "url": "https://ssc.gov.in" if "ssc" in title.lower() else ("https://www.rrbcdg.gov.in" if "rrb" in title.lower() else "https://careers.powergrid.in"),
                "app": "https://www.bsphcl.co.in" if "bsphcl" in title.lower() else ("https://www.uppcl.org" if "uppcl" in title.lower() else "https://careers.powergrid.in")
            })
    except Exception:
        pass

out = {
    "last_updated": datetime.datetime.now().strftime("%d %b %Y, %I:%M %p IST"),
    "jobs": jobs[:20]
}
with open("jobs.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
