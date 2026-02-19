"""
JobScanner - 100% Free Architecture Job Scraper
Uses python-jobspy: scrapes LinkedIn, Indeed, StepStone via RSS/public endpoints
No API key required. Runs on GitHub Actions (free).
"""
import json, os, re
from datetime import datetime, timezone, timedelta

try:
    from jobspy import scrape_jobs
    JOBSPY = True
except ImportError:
    JOBSPY = False

try:
    import requests
    from bs4 import BeautifulSoup
    REQUESTS = True
except ImportError:
    REQUESTS = False

DATA_FILE = "public/jobs.json"
MAX_JOBS  = 300

SEARCHES = [
    {"term": "Architekt", "location": "Stuttgart, Baden-Württemberg"},
    {"term": "Innenarchitekt", "location": "Stuttgart, Baden-Württemberg"},
    {"term": "Computational Designer", "location": "Germany"},
    {"term": "Architekt im Praktikum", "location": "Germany"},
    {"term": "Junior Architect", "location": "Stuttgart, Baden-Württemberg"},
    {"term": "3D Designer Architektur", "location": "Stuttgart, Baden-Württemberg"},
    {"term": "Interior Designer", "location": "Stuttgart, Baden-Württemberg"},
    {"term": "Architect", "location": "Baden-Württemberg"},
]

ROLE_MAP = [
    ("praktikum", "Praktikum"), ("intern", "Praktikum"),
    ("computational", "Computational"), ("parametric", "Computational"), ("grasshopper", "Computational"),
    ("3d", "3D Designer"), ("visual", "3D Designer"), ("render", "3D Designer"),
    ("interior", "Interior"), ("innen", "Interior"),
    ("art director", "Art Director"), ("creative", "Art Director"),
]

def classify_role(title):
    t = (title or "").lower()
    for kw, role in ROLE_MAP:
        if kw in t:
            return role
    return "Architekt"

def scrape_with_jobspy():
    results = []
    for s in SEARCHES:
        try:
            print(f"  Searching: {s['term']} in {s['location']}")
            jobs = scrape_jobs(
                site_name=["indeed", "linkedin", "glassdoor"],
                search_term=s["term"],
                location=s["location"],
                results_wanted=20,
                hours_old=24,
                country_indeed="Germany",
            )
            for _, row in jobs.iterrows():
                results.append({
                    "title":       str(row.get("title", "")),
                    "company":     str(row.get("company", "")),
                    "location":    str(row.get("location", "")),
                    "type":        classify_role(str(row.get("title", ""))),
                    "source":      str(row.get("site", "")),
                    "date_posted": str(row.get("date_posted", "")),
                    "url":         str(row.get("job_url", "")),
                })
        except Exception as e:
            print(f"  jobspy error for {s['term']}: {e}")
    return results

def scrape_german_architects_rss():
    """Scrape German-Architects.com job RSS (free, no key needed)"""
    results = []
    if not REQUESTS:
        return results
    url = "https://www.german-architects.com/en/jobs/rss"
    try:
        r = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(r.content, "xml")
        for item in soup.find_all("item")[:30]:
            title    = item.find("title")
            link     = item.find("link")
            pub_date = item.find("pubDate")
            desc     = item.find("description")
            if title and link:
                full_text = (title.text + " " + (desc.text if desc else "")).lower()
                arch_kws  = ["archit", "innen", "interior", "design", "computational", "3d", "praktikum"]
                if any(k in full_text for k in arch_kws):
                    results.append({
                        "title":       title.text.strip(),
                        "company":     "via German-Architects",
                        "location":    "Germany",
                        "type":        classify_role(title.text),
                        "source":      "German-Architects",
                        "date_posted": pub_date.text.strip() if pub_date else "",
                        "url":         link.text.strip(),
                    })
    except Exception as e:
        print(f"  german-architects RSS error: {e}")
    return results

def scrape_competitionline_rss():
    """Scrape Competitionline.com jobs RSS"""
    results = []
    if not REQUESTS:
        return results
    url = "https://www.competitionline.com/de/jobs/rss"
    try:
        r = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(r.content, "xml")
        for item in soup.find_all("item")[:30]:
            title    = item.find("title")
            link     = item.find("link")
            pub_date = item.find("pubDate")
            if title and link:
                results.append({
                    "title":       title.text.strip(),
                    "company":     "via Competitionline",
                    "location":    "Germany",
                    "type":        classify_role(title.text),
                    "source":      "Competitionline",
                    "date_posted": pub_date.text.strip() if pub_date else "",
                    "url":         link.text.strip(),
                })
    except Exception as e:
        print(f"  competitionline RSS error: {e}")
    return results

def scrape_linkedin_public():
    """Scrape LinkedIn public job search (no login required)"""
    results = []
    if not REQUESTS:
        return results
    searches = [
        ("Architekt", "Stuttgart%2C%20Baden-W%C3%BCrttemberg%2C%20Germany"),
        ("Innenarchitekt", "Germany"),
        ("Interior+Designer", "Stuttgart%2C%20Germany"),
        ("Computational+Designer", "Germany"),
        ("Praktikum+Architekt", "Germany"),
    ]
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
    }
    for term, loc in searches:
        try:
            url = f"https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords={term}&location={loc}&f_TPR=r86400&start=0"
            r = requests.get(url, headers=headers, timeout=15)
            soup = BeautifulSoup(r.text, "html.parser")
            for card in soup.find_all("div", class_=re.compile("job-search-card"))[:10]:
                title_el   = card.find("h3")
                company_el = card.find("h4")
                loc_el     = card.find("span", class_=re.compile("job-search-card__location"))
                link_el    = card.find("a", href=True)
                time_el    = card.find("time")
                if title_el and link_el:
                    results.append({
                        "title":       title_el.text.strip(),
                        "company":     company_el.text.strip() if company_el else "",
                        "location":    loc_el.text.strip() if loc_el else "Germany",
                        "type":        classify_role(title_el.text),
                        "source":      "LinkedIn",
                        "date_posted": time_el.get("datetime","") if time_el else "",
                        "url":         link_el["href"].split("?")[0],
                    })
        except Exception as e:
            print(f"  LinkedIn scrape error for {term}: {e}")
    return results

def scrape_stepstone_rss():
    """Scrape StepStone RSS feed for architecture jobs in Germany"""
    results = []
    if not REQUESTS:
        return results
    searches = ["Architekt", "Innenarchitekt", "Interior+Designer"]
    for term in searches:
        url = f"https://www.stepstone.de/rss/jobs/{term}/in-Deutschland"
        try:
            r = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
            soup = BeautifulSoup(r.content, "xml")
            for item in soup.find_all("item")[:15]:
                title    = item.find("title")
                link     = item.find("link")
                pub_date = item.find("pubDate")
                if title and link:
                    results.append({
                        "title":       title.text.strip(),
                        "company":     "via StepStone",
                        "location":    "Germany",
                        "type":        classify_role(title.text),
                        "source":      "StepStone",
                        "date_posted": pub_date.text.strip() if pub_date else "",
                        "url":         link.text.strip(),
                    })
        except Exception as e:
            print(f"  StepStone RSS error for {term}: {e}")
    return results

def main():
    print("JobScanner starting...")
    ts = datetime.now(timezone.utc).isoformat()
    new_jobs = []

    # Source 1: JobSpy (LinkedIn + Indeed + Glassdoor)
    if JOBSPY:
        print("[1/5] Running JobSpy scraper...")
        new_jobs += scrape_with_jobspy()
    else:
        print("[1/5] JobSpy not available, skipping...")

    # Source 2: German-Architects RSS
    print("[2/5] Scraping German-Architects RSS...")
    new_jobs += scrape_german_architects_rss()

    # Source 3: Competitionline RSS
    print("[3/5] Scraping Competitionline RSS...")
    new_jobs += scrape_competitionline_rss()

    # Source 4: LinkedIn public API
    print("[4/5] Scraping LinkedIn public listings...")
    new_jobs += scrape_linkedin_public()

    # Source 5: StepStone RSS
    print("[5/5] Scraping StepStone RSS...")
    new_jobs += scrape_stepstone_rss()

    # Tag all with timestamp and determine scan slot
    hour = datetime.now(timezone.utc).hour
    if hour == 8:
        scan_id, scan_label = "morning", "Morning Scan"
    elif hour == 13:
        scan_id, scan_label = "afternoon", "Afternoon Scan"
    else:
        scan_id, scan_label = "evening", "Evening Scan"

    for j in new_jobs:
        j["fetched_at"]  = ts
        j["scan_id"]     = scan_id
        j["scan_label"]  = scan_label

    # Load existing, deduplicate by URL
    os.makedirs("public", exist_ok=True)
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            existing = json.load(f)
    else:
        existing = []

    existing_urls = {j.get("url","") for j in existing if j.get("url")}
    added = [j for j in new_jobs if j.get("url") and j["url"] not in existing_urls]

    all_jobs = added + existing
    all_jobs = all_jobs[:MAX_JOBS]

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(all_jobs, f, ensure_ascii=False, indent=2)

    print(f"Done. Added {len(added)} new jobs. Total: {len(all_jobs)}")

if __name__ == "__main__":
    main()
