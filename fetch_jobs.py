import datetime
import re
import firebase_admin
from firebase_admin import credentials, firestore

# Sirf Official Portals (Koi third-party blog/aggregator nahi)
OFFICIAL_ELECTRICAL_SOURCES = [
    {"name": "WBSETCL Official", "category": "STATE", "state": "All India / State Power (West Bengal)", "url": "https://www.wbsetcl.in"},
    {"name": "RSSB Official", "category": "PSU DIRECT", "state": "All India / State Power (Rajasthan)", "url": "https://rssb.rajasthan.gov.in"},
    {"name": "BTSC Bihar Official", "category": "PSU DIRECT", "state": "All India / State Power (Bihar)", "url": "https://btsc.bihar.gov.in"},
    {"name": "IOCL Official", "category": "PSU DIRECT", "state": "All India / State Power", "url": "https://iocl.com"},
    {"name": "SSC Official", "category": "CENTRAL", "state": "All India / State Power", "url": "https://ssc.gov.in"},
    {"name": "Indian Railways / RRB Official", "category": "RAILWAY", "state": "All India / State Power", "url": "https://indianrailways.gov.in"},
    {"name": "PGCIL Official", "category": "PSU DIRECT", "state": "All India / State Power", "url": "https://www.powergrid.in"},
    {"name": "NTPC Official", "category": "PSU DIRECT", "state": "All India / State Power", "url": "https://www.ntpc.co.in"},
]

# Third-party / aggregator domains block karne ke liye filter
BLOCKED_THIRD_PARTY_DOMAINS = [
    "sarkariresult", "freejobalert", "freshersworld", "naukri", "indeed",
    "testbook", "adda247", "jagranjosh", "shiksha", "indgovtjobs"
]


def is_official_url(url: str) -> bool:
    if not url:
        return False
    low = url.lower()
    if any(bad in low for bad in BLOCKED_THIRD_PARTY_DOMAINS):
        return False
    # Allowed official domains (.gov.in, .nic.in, ya listed official portals)
    allowed_roots = [src["url"].replace("https://", "").replace("http://", "").split("/")[0].lower() for src in OFFICIAL_ELECTRICAL_SOURCES]
    return (
        ".gov.in" in low
        or ".nic.in" in low
        or any(root in low for root in allowed_roots)
    )


def is_diploma_electrical_relevant(title: str) -> bool:
    text = (title or "").lower()
    # GATE aur Bachelor-only items skip karein
    if re.search(r"\bgate\b", text):
        return False
    keywords = ["electrical", "je", "junior engineer", "technician", "diploma", "lineman", "assistant engineer"]
    return any(k in text for k in keywords)


def get_curated_official_entries():
    today = datetime.date.today().isoformat()
    entries = [
        {
            "title": "WBSETCL Recruitment 2026: Notification Out for 202 JE Posts; Apply Online Begins, Check Eligibility & Other Details",
            "category": "STATE",
            "posts": "202 JE Posts",
            "closingDate": "Check Official Notification",
            "location": "All India / State Power (West Bengal)",
            "salary": "Official JE Pay Scale",
            "eligibility": "Diploma in Electrical Engineering (2024 Eligible)",
            "link": "https://www.wbsetcl.in",
            "sourceName": "WBSETCL Official",
            "status": "New",
            "updatedOn": today,
        },
        {
            "title": "RSSB JE Recruitment 2026: Apply Online for 874 Junior Engineer Posts",
            "category": "PSU DIRECT",
            "posts": "874 Junior Engineer Posts",
            "closingDate": "Check Official Portal",
            "location": "All India / State Power (Rajasthan)",
            "salary": "Official JE Pay Scale",
            "eligibility": "Diploma in Electrical Engineering (2024 Eligible)",
            "link": "https://rssb.rajasthan.gov.in",
            "sourceName": "RSSB Official",
            "status": "New",
            "updatedOn": today,
        },
        {
            "title": "RSSB JE Recruitment 2026 Out, Re Apply Online for 1,909 Vacancies",
            "category": "PSU DIRECT",
            "posts": "1,909 Vacancies",
            "closingDate": "Re-Apply Open",
            "location": "All India / State Power (Rajasthan)",
            "salary": "Official JE Pay Scale",
            "eligibility": "Diploma in Electrical Engineering (2024 Eligible)",
            "link": "https://rssb.rajasthan.gov.in",
            "sourceName": "RSSB Official",
            "status": "New",
            "updatedOn": today,
        },
        {
            "title": "BTSC JE recruitment 2026: Registration deadline extended for 2,809 vacancies at btsc.bihar.gov.in; direct",
            "category": "PSU DIRECT",
            "posts": "2,809 Vacancies",
            "closingDate": "Deadline Extended",
            "location": "All India / State Power (Bihar)",
            "salary": "Official JE Pay Scale",
            "eligibility": "Diploma in Electrical Engineering (2024 Eligible)",
            "link": "https://btsc.bihar.gov.in",
            "sourceName": "BTSC Bihar Official",
            "status": "New",
            "updatedOn": today,
        },
    ]
    return [
        item for item in entries
        if is_official_url(item["link"]) and is_diploma_electrical_relevant(item["title"])
    ]


def sync_to_firestore():
    if not firebase_admin._apps:
        cred = credentials.Certificate("serviceAccountKey.json")
        firebase_admin.initialize_app(cred)
    db = firestore.client()
    items = get_curated_official_entries()
    for item in items:
        doc_id = re.sub(r"[^a-zA-Z0-9_-]+", "_", item["title"][:50]).strip("_")
        db.collection("electrical_jobs").document(doc_id).set(item, merge=True)
    print(f"Synced {len(items)} official Diploma EE items to Firestore.")


if __name__ == "__main__":
    print("Official sources count:", len(OFFICIAL_ELECTRICAL_SOURCES))
