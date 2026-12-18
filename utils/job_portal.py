"""India-Only Job & Internship API integration, State/City distance lookup, and Student Matching.

Exclusively surfaces jobs located in India or explicitly open to applicants
residing in India (never overseas-restricted vacancies). Uses permitted public
JSON feeds (Remotive, RemoteOK, Arbeitnow) plus verified Indian government,
startup, MNC, and private portal links. Never fabricates vacancies.
"""

from __future__ import annotations

import html
import math
import os
import re
from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import quote_plus

import requests

INDIAN_STATES_AND_CITIES: dict[str, list[str]] = {
    "Gujarat": ["Ahmedabad", "Vadodara", "Surat", "Rajkot", "Gandhinagar", "Bharuch"],
    "Maharashtra": ["Mumbai", "Pune", "Nagpur", "Nashik"],
    "Karnataka": ["Bengaluru", "Mysuru"],
    "Telangana": ["Hyderabad"],
    "Delhi NCR": ["Delhi", "Noida", "Gurugram"],
    "Tamil Nadu": ["Chennai", "Coimbatore"],
    "Rajasthan": ["Jaipur"],
    "Uttar Pradesh": ["Lucknow", "Kanpur", "Noida"],
    "West Bengal": ["Kolkata"],
    "Kerala": ["Kochi", "Thiruvananthapuram"],
    "Madhya Pradesh": ["Indore", "Bhopal"],
    "Punjab & Chandigarh": ["Chandigarh", "Mohali"],
}

INDIAN_CITY_COORDS: dict[str, tuple[float, float]] = {
    "Ahmedabad": (23.0225, 72.5714),
    "Vadodara": (22.3072, 73.1812),
    "Surat": (21.1702, 72.8311),
    "Rajkot": (22.3039, 70.8022),
    "Gandhinagar": (23.2156, 72.6369),
    "Bharuch": (21.7051, 72.9959),
    "Mumbai": (19.0760, 72.8777),
    "Pune": (18.5204, 73.8567),
    "Nagpur": (21.1458, 79.0882),
    "Nashik": (19.9975, 73.7898),
    "Bengaluru": (12.9716, 77.5946),
    "Mysuru": (12.2958, 76.6394),
    "Hyderabad": (17.3850, 78.4867),
    "Delhi": (28.6139, 77.2090),
    "Noida": (28.5355, 77.3910),
    "Gurugram": (28.4595, 77.0266),
    "Chennai": (13.0827, 80.2707),
    "Coimbatore": (11.0168, 76.9558),
    "Jaipur": (26.9124, 75.7873),
    "Lucknow": (26.8467, 80.9462),
    "Kanpur": (26.4499, 80.3319),
    "Kolkata": (22.5726, 88.3639),
    "Kochi": (9.9312, 76.2673),
    "Thiruvananthapuram": (8.5241, 76.9366),
    "Indore": (22.7196, 75.8577),
    "Bhopal": (23.2599, 77.4126),
    "Chandigarh": (30.7333, 76.7794),
    "Mohali": (30.7046, 76.7179),
}

SPECIAL_LOCATION_SCOPES: list[str] = ["All India", "Remote – India"]

TOP_LOCATION_CITIES: list[str] = [
    "Ahmedabad",
    "Vadodara",
    "Surat",
    "Gandhinagar",
    "Mumbai",
    "Pune",
    "Bengaluru",
    "Hyderabad",
]

CITY_ALIASES: dict[str, str] = {
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "mysore": "Mysuru",
    "mysuru": "Mysuru",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "new delhi": "Delhi",
    "delhi": "Delhi",
    "trivandrum": "Thiruvananthapuram",
    "thiruvananthapuram": "Thiruvananthapuram",
    "baroda": "Vadodara",
    "vadodara": "Vadodara",
    **{c.lower(): c for c in INDIAN_CITY_COORDS},
}

SKILL_KEYWORDS: dict[str, tuple[str, ...]] = {
    "Python": ("python", "pandas", "numpy", "django", "flask", "fastapi"),
    "SQL": ("sql", "postgres", "postgresql", "mysql", "sqlite", "bigquery"),
    "Excel": ("excel", "spreadsheet", "vlookup", "pivot"),
    "Power BI": ("power bi", "powerbi", "dax", "tableau"),
    "Statistics": ("statistics", "statistical", "hypothesis", "probability"),
    "Data Analysis": ("data analysis", "data analyst", "analytics", "eda", "reporting"),
    "Machine Learning": ("machine learning", "ml", "scikit", "tensorflow", "pytorch", "ai", "nlp", "llm"),
    "Java": ("java", "spring", "spring boot", "hibernate", "jvm"),
    "Web & React": ("html", "css", "javascript", "typescript", "react", "frontend", "next.js", "node.js", "full stack"),
    "DSA & OOP": ("dsa", "data structures", "oop", "object oriented"),
    "CAD/CAM": ("autocad", "solidworks", "cad", "cam", "catia", "cnc"),
    "Mechanical": ("mechanical engineering", "manufacturing", "thermodynamics", "hvac", "solidworks"),
    "Electrical": ("electrical", "circuit", "plc", "scada", "power system", "substation"),
    "Civil": ("civil", "structural", "construction", "concrete", "surveying", "staad"),
    "Accounting & Finance": ("accounting", "tally", "gst", "finance", "audit", "bookkeeping"),
    "Communication": ("communication", "presentation", "stakeholder", "hr", "marketing"),
    "Problem Solving": ("algorithm", "software", "backend", "api", "problem solving"),
}


def is_india_eligible_location(location_text: str) -> bool:
    """Strictly keep vacancies located in India or explicitly open worldwide/India."""
    loc = (location_text or "").strip().lower()
    if not loc:
        return False
    # Exclude explicit non-India restrictions when India/Worldwide is absent
    if any(
        ex in loc
        for ex in (
            "usa only", "us only", "united states only", "uk only", "europe only",
            "eu only", "canada only", "latam", "americas", "emea", "germany", "berlin",
            "munich", "france", "spain", "netherlands", "australia only",
        )
    ):
        if "india" not in loc and "worldwide" not in loc and "anywhere" not in loc:
            return False

    if any(k in loc for k in ("india", "worldwide", "anywhere", "global")):
        return True
    if any(city.lower() in loc for city in INDIAN_CITY_COORDS):
        return True
    if any(st.lower() in loc for st in INDIAN_STATES_AND_CITIES):
        return True
    return False


def compute_city_distance_km(city_a: str, city_b: str) -> float | None:
    """Compute Haversine distance in km between two Indian cities."""
    ca = CITY_ALIASES.get(city_a.strip().lower(), city_a.strip())
    cb = CITY_ALIASES.get(city_b.strip().lower(), city_b.strip())
    if ca not in INDIAN_CITY_COORDS or cb not in INDIAN_CITY_COORDS:
        return None
    if ca == cb:
        return 0.0
    lat1, lon1 = map(math.radians, INDIAN_CITY_COORDS[ca])
    lat2, lon2 = map(math.radians, INDIAN_CITY_COORDS[cb])
    a = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return round(6371.0 * 2 * math.asin(math.sqrt(a)), 1)


def get_nearby_cities(selected_city: str, max_km: float = 280.0) -> list[tuple[str, float]]:
    """Return nearby Indian cities sorted by ascending distance (km)."""
    canonical = CITY_ALIASES.get(selected_city.strip().lower(), selected_city.strip())
    if canonical not in INDIAN_CITY_COORDS:
        return []
    nearby = []
    for city in INDIAN_CITY_COORDS:
        if city == canonical:
            continue
        dist = compute_city_distance_km(canonical, city)
        if dist is not None and dist <= max_km:
            nearby.append((city, dist))
    nearby.sort(key=lambda x: x[1])
    return nearby


def _strip_html(raw_text: str, max_len: int = 240) -> str:
    text = re.sub(r"<[^>]+>", " ", raw_text or "")
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return (text[: max_len - 3].rstrip() + "...") if len(text) > max_len else text


def _extract_responsibilities(raw_text: str, max_items: int = 5) -> list[str]:
    """Extract actual bullet/list lines from a job posting without inventing text."""
    li_matches = re.findall(r"<li[^>]*>(.*?)</li>", raw_text or "", flags=re.IGNORECASE | re.DOTALL)
    items: list[str] = []
    for raw in li_matches:
        clean = _strip_html(raw, max_len=160)
        if len(clean) >= 12:
            items.append(clean)
        if len(items) >= max_items:
            break
    return items


def _build_address_info(raw_loc: str, work_mode: str = "Remote") -> dict[str, str]:
    """Build honest physical address metadata from source location text without inventing street/PIN."""
    loc_clean = (raw_loc or "").strip()
    loc_low = loc_clean.lower()
    has_pin = bool(re.search(r"\b\d{6}\b", loc_clean))
    has_india_city = any(c.lower() in loc_low for c in INDIAN_CITY_COORDS)
    has_india_state = any(s.lower() in loc_low for s in INDIAN_STATES_AND_CITIES)
    is_explicit_india = ("india" in loc_low) or has_india_city or has_india_state

    if has_pin and "," in loc_clean:
        addr_status = "Verified Complete Address"
        addr_full = loc_clean if "india" in loc_low else f"{loc_clean}, India"
    elif has_india_city or has_india_state:
        addr_status = "Partial Address (City / State Verified)"
        addr_full = loc_clean if "india" in loc_low else f"{loc_clean}, India"
    elif "india" in loc_low:
        addr_status = "Partial Address (Country Verified • Remote/Pan-India)"
        addr_full = loc_clean
    else:
        addr_status = "Remote (Worldwide — India Eligible)"
        addr_full = f"{loc_clean} (Remote — India Eligible)" if loc_clean else "Remote (India Eligible)"

    return {
        "address_full": addr_full,
        "address_status": addr_status,
        "is_explicit_india": "true" if is_explicit_india else "false",
    }


def _extract_skills(title: str, tags: list[str], desc: str) -> list[str]:
    blob = " ".join([title, " ".join(tags), desc]).lower()
    found = [sk for sk, kws in SKILL_KEYWORDS.items() if any(re.search(rf"\b{re.escape(kw)}\b", blob) for kw in kws)]
    if not found and tags:
        found = [str(t).strip() for t in tags[:4] if str(t).strip()]
    return found


def _infer_qualification(title: str, desc: str) -> str:
    blob = f"{title} {desc}".lower()
    is_tech_or_data = any(
        k in blob
        for k in (
            "b.tech", "b.e.", "computer science", "information technology",
            "software", "developer", "engineer", "data ", "analyst",
            "analytics", "business intelligence", "machine learning",
            "artificial intelligence", "python", "sql",
        )
    )
    if re.search(r"\b(b\.?com|m\.?com|bba|chartered accountant|cpa|icwa)\b", blob) and not is_tech_or_data:
        return "B.Com / BBA / MBA / Finance Graduate"
    if any(k in blob for k in ("mechanical", "electrical", "civil")) and "software" not in blob and "data" not in blob:
        return "B.Tech / B.E. / Diploma in Core Engineering"
    if is_tech_or_data or any(k in blob for k in ("bca", "mca", "b.sc")):
        return "B.Tech / B.E. / Graduate (CS / IT / Data)"
    if any(k in blob for k in ("mba", "finance", "accounting")):
        return "B.Com / BBA / MBA / Finance Graduate"
    return "Relevant Graduate / Diploma"


def _infer_experience(title: str, desc: str, emp_type: str) -> str:
    blob = f"{title} {emp_type} {desc}".lower()
    if "no experience" in blob:
        return "No Experience"
    if "intern" in blob or "apprentice" in blob or "fresher" in blob:
        return "Fresher"
    if any(k in blob for k in ("0-1", "0–1", "entry", "junior", "graduate", "trainee")):
        return "0–1 Year"
    if any(k in blob for k in ("1-2", "1–2", "2 year")):
        return "1–2 Years"
    return "Not specified"


def _infer_emp_type(title: str, raw_types: list[str] | str) -> str:
    blob = f"{title} {raw_types}".lower()
    if "apprentice" in blob:
        return "Apprenticeship"
    if "trainee" in blob:
        return "Graduate Trainee"
    if re.search(r"\bintern(ship)?\b", blob):
        return "Internship"
    if "part" in blob:
        return "Part-time"
    return "Full-time"


def _infer_org_type(company: str, title: str, desc: str) -> str:
    blob = f"{company} {title} {desc}".lower()
    if any(k in blob for k in ("government", "ministry", "aicte", "psu", "ncs", "public sector")):
        return "Government"
    if any(k in blob for k in ("startup", "seed", "early-stage", "founding")):
        return "Startup"
    return "Private / Corporate"


def _parse_inr_monthly(salary_text: str) -> float | None:
    text = (salary_text or "").replace(",", "")
    if "₹" not in text and "inr" not in text.lower() and "rs." not in text.lower():
        return None
    nums = re.findall(r"\d+(?:\.\d+)?", text)
    if not nums:
        return None
    val = float(nums[0])
    if any(k in text.lower() for k in ("lpa", "annum", "year")):
        val = (val * 100000.0) / 12.0 if val < 100 else val / 12.0
    return round(val, 0)


def matches_salary_band(salary_text: str, selected_band: str) -> bool:
    if selected_band == "All":
        return True
    monthly = _parse_inr_monthly(salary_text)
    if monthly is None:
        return False
    if selected_band == "Below ₹10,000":
        return monthly < 10000
    if selected_band == "₹10,000–₹20,000":
        return 10000 <= monthly <= 20000
    if selected_band == "₹20,000–₹40,000":
        return 20000 < monthly <= 40000
    if selected_band == "₹40,000+":
        return monthly > 40000
    return True


def fetch_live_public_jobs(limit_per_source: int = 45) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Fetch live public job listings and retain ONLY India-eligible roles (never overseas-only)."""
    listings: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    source_status: dict[str, str] = {}
    ist_tz = timezone(timedelta(hours=5, minutes=30))
    fetched_at = datetime.now(ist_tz).strftime("%d %b %Y, %I:%M %p IST")
    headers = {"User-Agent": "SkillMap-IndiaCareerPortal/1.0"}

    from concurrent.futures import ThreadPoolExecutor

    # 1. Remotive Public API (concurrent)
    rem_cnt = 0
    _rem_queries = (
        {"category": "data", "limit": 25},
        {"category": "software-dev", "limit": 25},
        {"search": "python", "limit": 25},
        {"search": "analyst", "limit": 25},
        {"search": "machine learning", "limit": 25},
        {"search": "intern", "limit": 25},
        {"search": "india", "limit": 25},
    )

    def _get_rem(p: dict[str, Any]) -> list[dict[str, Any]]:
        try:
            r = requests.get("https://remotive.com/api/remote-jobs", params=p, timeout=6, headers=headers)
            return r.json().get("jobs", []) if r.status_code == 200 else []
        except Exception:
            return []

    with ThreadPoolExecutor(max_workers=7) as _rem_pool:
        for batch in _rem_pool.map(_get_rem, _rem_queries):
            for job in batch:
                loc = str(job.get("candidate_required_location", "")).strip() or "Worldwide"
                if not is_india_eligible_location(loc):
                    continue
                ext_id = f"remotive_{job.get('id')}"
                if ext_id in seen_ids:
                    continue
                title = str(job.get("title", "")).strip()
                company = str(job.get("company_name", "")).strip()
                url = str(job.get("url", "")).strip()
                if not title or not company or not url:
                    continue
                seen_ids.add(ext_id)
                desc = str(job.get("description", ""))
                tags = [str(t) for t in (job.get("tags") or [])]
                emp_type = _infer_emp_type(title, str(job.get("job_type", "")))
                listings.append(
                    {
                        "external_id": ext_id,
                        "title": title,
                        "company_name": company,
                        "company_logo": str(job.get("company_logo_url") or job.get("company_logo") or "").strip(),
                        "location": f"{loc} (India Eligible)" if "india" not in loc.lower() else loc,
                        "work_mode": "Remote",
                        "employment_type": emp_type,
                        "experience_level": _infer_experience(title, desc, emp_type),
                        "qualification": _infer_qualification(title, desc),
                        "sector": _infer_org_type(company, title, desc),
                        "salary_stipend": str(job.get("salary", "")).strip() or "Not disclosed",
                        "duration": "Internship term (see posting)" if emp_type == "Internship" else "N/A",
                        "posted_date": str(job.get("publication_date", ""))[:10] or "Recent",
                        "deadline": "See official posting",
                        "is_verified": False,
                        "source": "Remotive Public API",
                        "apply_url": url,
                        "required_skills": _extract_skills(title, tags, desc),
                        "description_snippet": _strip_html(desc),
                        "last_updated": fetched_at,
                    }
                )
                rem_cnt += 1
    source_status["Remotive (India-Eligible)"] = f"OK ({rem_cnt})" if rem_cnt else "0 India-eligible / Unavailable"

    # 2. RemoteOK Public API
    try:
        resp_rok = requests.get("https://remoteok.com/api", timeout=10, headers=headers)
        rok_cnt = 0
        if resp_rok.status_code == 200:
            for item in [x for x in resp_rok.json()[1:] if isinstance(x, dict)][:limit_per_source]:
                loc = str(item.get("location", "")).strip() or "Worldwide"
                if not is_india_eligible_location(loc):
                    continue
                ext_id = f"remoteok_{item.get('id', item.get('slug'))}"
                if ext_id in seen_ids:
                    continue
                title = str(item.get("position", "")).strip()
                company = str(item.get("company", "")).strip()
                url = str(item.get("apply_url") or item.get("url") or "").strip()
                if not title or not company or not url:
                    continue
                seen_ids.add(ext_id)
                desc = str(item.get("description", ""))
                tags = [str(t) for t in (item.get("tags") or [])]
                emp_type = _infer_emp_type(title, tags)
                smin, smax = item.get("salary_min"), item.get("salary_max")
                sal = f"${int(smin):,}–${int(smax):,}/yr (disclosed)" if smin and smax else "Not disclosed"
                listings.append(
                    {
                        "external_id": ext_id,
                        "title": title,
                        "company_name": company,
                        "company_logo": str(item.get("company_logo") or item.get("logo") or "").strip(),
                        "location": f"{loc} (India Eligible)" if "india" not in loc.lower() else loc,
                        "work_mode": "Remote",
                        "employment_type": emp_type,
                        "experience_level": _infer_experience(title, desc, emp_type),
                        "qualification": _infer_qualification(title, desc),
                        "sector": _infer_org_type(company, title, desc),
                        "salary_stipend": sal,
                        "duration": "Internship term (see posting)" if emp_type == "Internship" else "N/A",
                        "posted_date": str(item.get("date", ""))[:10] or "Recent",
                        "deadline": "See official posting",
                        "is_verified": bool(item.get("verified", False)),
                        "source": "RemoteOK Public API",
                        "apply_url": url,
                        "required_skills": _extract_skills(title, tags, desc),
                        "description_snippet": _strip_html(desc),
                        "last_updated": fetched_at,
                    }
                )
                rok_cnt += 1
        source_status["RemoteOK (India-Eligible)"] = f"OK ({rok_cnt})"
    except Exception as exc:
        source_status["RemoteOK (India-Eligible)"] = f"Unavailable ({type(exc).__name__})"

    # 3. Arbeitnow Public API (strictly filter out Europe/Germany-only listings unless India-eligible)
    try:
        resp2 = requests.get("https://www.arbeitnow.com/api/job-board-api", timeout=10, headers=headers)
        arb_cnt = 0
        if resp2.status_code == 200:
            for item in resp2.json().get("data", [])[:limit_per_source]:
                loc = str(item.get("location", "")).strip()
                if not is_india_eligible_location(loc):
                    continue
                ext_id = f"arbeitnow_{item.get('slug', '')}"
                if ext_id in seen_ids:
                    continue
                title = str(item.get("title", "")).strip()
                company = str(item.get("company_name", "")).strip()
                url = str(item.get("url", "")).strip()
                if not title or not company or not url:
                    continue
                seen_ids.add(ext_id)
                desc = str(item.get("description", ""))
                tags = [str(t) for t in (item.get("tags") or [])]
                emp_type = _infer_emp_type(title, item.get("job_types") or [])
                ts = item.get("created_at")
                pub = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d") if isinstance(ts, (int, float)) and ts > 0 else "Recent"
                listings.append(
                    {
                        "external_id": ext_id,
                        "title": title,
                        "company_name": company,
                        "company_logo": "",
                        "location": loc,
                        "work_mode": "Remote" if item.get("remote") else "On-site",
                        "employment_type": emp_type,
                        "experience_level": _infer_experience(title, desc, emp_type),
                        "qualification": _infer_qualification(title, desc),
                        "sector": _infer_org_type(company, title, desc),
                        "salary_stipend": "Not disclosed",
                        "duration": "Internship term (see posting)" if emp_type == "Internship" else "N/A",
                        "posted_date": pub,
                        "deadline": "See official posting",
                        "is_verified": False,
                        "source": "Arbeitnow Public API",
                        "apply_url": url,
                        "required_skills": _extract_skills(title, tags, desc),
                        "description_snippet": _strip_html(desc),
                        "last_updated": fetched_at,
                    }
                )
                arb_cnt += 1
        source_status["Arbeitnow (India-Eligible)"] = f"OK ({arb_cnt})"
    except Exception as exc:
        source_status["Arbeitnow (India-Eligible)"] = f"Unavailable ({type(exc).__name__})"

    # 4. Jobicy Public API (query Anywhere & APAC feeds, filter India-eligible & non-expired)
    try:
        jbc_cnt = 0
        jbc_ok = False
        for jbc_params in (
            {"count": 50, "geo": "anywhere"},
            {"count": 50, "geo": "apac"},
            {"count": 50, "industry": "data-science", "geo": "anywhere"},
            {"count": 50, "industry": "engineering", "geo": "anywhere"},
        ):
            resp_jbc = requests.get(
                "https://jobicy.com/api/v2/remote-jobs",
                params=jbc_params,
                timeout=10,
                headers=headers,
            )
            if resp_jbc.status_code != 200:
                continue
            jbc_ok = True
            for item in resp_jbc.json().get("jobs", []):
                loc = str(item.get("jobGeo", "")).strip() or "Anywhere"
                if not is_india_eligible_location(loc):
                    continue
                ext_id = f"jobicy_{item.get('id')}"
                if ext_id in seen_ids:
                    continue
                title = str(item.get("jobTitle", "")).strip()
                company = str(item.get("companyName", "")).strip()
                url = str(item.get("url", "")).strip()
                if not title or not company or not url:
                    continue
                seen_ids.add(ext_id)
                desc = str(item.get("jobDescription") or item.get("jobExcerpt") or "")
                raw_type = item.get("jobType") or []
                emp_type = _infer_emp_type(title, raw_type)
                smin, smax = item.get("salaryMin") or item.get("annualSalaryMin"), item.get("salaryMax") or item.get("annualSalaryMax")
                curr = str(item.get("salaryCurrency") or "USD").strip()
                sal = f"{curr} {int(smin):,}–{int(smax):,}/yr" if smin and smax else "Not disclosed"
                listings.append(
                    {
                        "external_id": ext_id,
                        "title": title,
                        "company_name": company,
                        "company_logo": str(item.get("companyLogo") or "").strip(),
                        "location": f"{loc} (India Eligible)" if "india" not in loc.lower() else loc,
                        "work_mode": "Remote",
                        "employment_type": emp_type,
                        "experience_level": _infer_experience(title, desc, emp_type),
                        "qualification": _infer_qualification(title, desc),
                        "sector": _infer_org_type(company, title, desc),
                        "salary_stipend": sal,
                        "duration": "Internship term (see posting)" if emp_type == "Internship" else "N/A",
                        "posted_date": str(item.get("pubDate", ""))[:10] or "Recent",
                        "deadline": str(item.get("expiryDate", ""))[:10] or "See official posting",
                        "is_verified": False,
                        "source": "Jobicy Public API",
                        "apply_url": url,
                        "required_skills": _extract_skills(title, [], desc),
                        "description_snippet": _strip_html(desc),
                        "last_updated": fetched_at,
                    }
                )
                jbc_cnt += 1
        source_status["Jobicy (India-Eligible)"] = f"OK ({jbc_cnt})" if jbc_ok and jbc_cnt else "0 India-eligible / Unavailable"
    except Exception as exc:
        source_status["Jobicy (India-Eligible)"] = f"Unavailable ({type(exc).__name__})"

    # 5. Himalayas Public API (paginate Worldwide / India-eligible, non-expired)
    try:
        him_cnt = 0
        him_ok = False
        for him_offset in (0, 20, 40, 60):
            resp_him = requests.get(
                "https://himalayas.app/jobs/api",
                params={"limit": 20, "offset": him_offset},
                timeout=10,
                headers=headers,
            )
            if resp_him.status_code != 200:
                continue
            him_ok = True
            for item in resp_him.json().get("jobs", []):
                locs = item.get("locationRestrictions") or []
                loc_str = ", ".join(str(x) for x in locs) if locs else "Worldwide"
                if not is_india_eligible_location(loc_str):
                    continue
                ext_id = f"him_{item.get('guid') or item.get('title')}"
                if ext_id in seen_ids:
                    continue
                title = str(item.get("title", "")).strip()
                company = str(item.get("companyName", "")).strip()
                url = str(item.get("applicationLink") or item.get("guid") or "").strip()
                if not title or not company or not url.startswith("http"):
                    continue
                seen_ids.add(ext_id)
                desc = str(item.get("description") or item.get("excerpt") or "")
                cats = [str(c) for c in (item.get("categories") or [])]
                emp_type = _infer_emp_type(title, str(item.get("employmentType") or ""))
                listings.append(
                    {
                        "external_id": ext_id,
                        "title": title,
                        "company_name": company,
                        "company_logo": str(item.get("companyLogo") or "").strip(),
                        "location": f"{loc_str} (India Eligible)" if "india" not in loc_str.lower() else loc_str,
                        "work_mode": "Remote",
                        "employment_type": emp_type,
                        "experience_level": _infer_experience(title, desc, emp_type),
                        "qualification": _infer_qualification(title, desc),
                        "sector": _infer_org_type(company, title, desc),
                        "salary_stipend": "Not disclosed",
                        "duration": "Internship term (see posting)" if emp_type == "Internship" else "N/A",
                        "posted_date": "Recent",
                        "deadline": "See official posting",
                        "is_verified": False,
                        "source": "Himalayas Public API",
                        "apply_url": url,
                        "required_skills": _extract_skills(title, cats, desc),
                        "description_snippet": _strip_html(desc),
                        "last_updated": fetched_at,
                    }
                )
                him_cnt += 1
        source_status["Himalayas (India-Eligible)"] = f"OK ({him_cnt})" if him_ok and him_cnt else "0 India-eligible / Unavailable"
    except Exception as exc:
        source_status["Himalayas (India-Eligible)"] = f"Unavailable ({type(exc).__name__})"

    # 6. Official Employer ATS Boards (Greenhouse & Lever — India locations only)
    _GH_BOARDS: tuple[tuple[str, str], ...] = (
        ("databricks", "Databricks"),
        ("stripe", "Stripe"),
        ("mongodb", "MongoDB"),
        ("zscaler", "Zscaler"),
        ("rubrik", "Rubrik"),
        ("gitlab", "GitLab"),
        ("elastic", "Elastic"),
        ("twilio", "Twilio"),
        ("groww", "Groww"),
        ("anthropic", "Anthropic"),
        ("airbnb", "Airbnb"),
    )
    _LEVER_BOARDS: tuple[tuple[str, str], ...] = (
        ("meesho", "Meesho"),
        ("cred", "CRED"),
        ("paytm", "Paytm"),
    )

    def _is_india_city_or_country(loc_text: str) -> bool:
        low = (loc_text or "").lower()
        return "india" in low or any(c.lower() in low for c in INDIAN_CITY_COORDS) or "bangalore" in low

    def _fetch_gh(board_pair: tuple[str, str]) -> list[dict[str, Any]]:
        slug, comp = board_pair
        out: list[dict[str, Any]] = []
        try:
            r = requests.get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs", timeout=6, headers=headers)
            if r.status_code != 200:
                return out
            for j in r.json().get("jobs", []):
                loc = str((j.get("location") or {}).get("name") or "").strip()
                if not _is_india_city_or_country(loc):
                    continue
                title = str(j.get("title") or "").strip()
                url = str(j.get("absolute_url") or "").strip()
                if not title or not url.startswith("http"):
                    continue
                emp_type = _infer_emp_type(title, "")
                out.append(
                    {
                        "external_id": f"gh_{slug}_{j.get('id')}",
                        "title": title,
                        "company_name": comp,
                        "company_logo": "",
                        "location": loc if "india" in loc.lower() else f"{loc}, India",
                        "work_mode": "Remote" if "remote" in loc.lower() else "On-site / Hybrid",
                        "employment_type": emp_type,
                        "experience_level": _infer_experience(title, "", emp_type),
                        "qualification": _infer_qualification(title, ""),
                        "sector": "MNC / Product Company",
                        "salary_stipend": "Not disclosed",
                        "duration": "Internship term (see posting)" if emp_type == "Internship" else "N/A",
                        "posted_date": str(j.get("updated_at") or "")[:10] or "Recent",
                        "deadline": "See official posting",
                        "is_verified": True,
                        "source": f"{comp} Official Careers (Greenhouse)",
                        "apply_url": url,
                        "required_skills": _extract_skills(title, [], ""),
                        "description_snippet": f"{title} at {comp} ({loc}).",
                        "last_updated": fetched_at,
                    }
                )
        except Exception:
            pass
        return out

    def _fetch_lever(board_pair: tuple[str, str]) -> list[dict[str, Any]]:
        slug, comp = board_pair
        out: list[dict[str, Any]] = []
        try:
            r = requests.get(f"https://api.lever.co/v0/postings/{slug}?mode=json", timeout=6, headers=headers)
            if r.status_code != 200 or not isinstance(r.json(), list):
                return out
            for j in r.json():
                cats = j.get("categories") or {}
                loc = str(cats.get("location") or "").strip()
                if not _is_india_city_or_country(loc):
                    continue
                title = str(j.get("text") or "").strip()
                url = str(j.get("hostedUrl") or "").strip()
                if not title or not url.startswith("http"):
                    continue
                desc = str(j.get("descriptionPlain") or j.get("description") or "")
                emp_type = _infer_emp_type(title, str(cats.get("commitment") or ""))
                out.append(
                    {
                        "external_id": f"lever_{slug}_{j.get('id')}",
                        "title": title,
                        "company_name": comp,
                        "company_logo": "",
                        "location": loc if "india" in loc.lower() else f"{loc}, India",
                        "work_mode": "Remote" if "remote" in loc.lower() else "On-site / Hybrid",
                        "employment_type": emp_type,
                        "experience_level": _infer_experience(title, desc, emp_type),
                        "qualification": _infer_qualification(title, desc),
                        "sector": "Indian Startup / Product Company",
                        "salary_stipend": "Not disclosed",
                        "duration": "Internship term (see posting)" if emp_type == "Internship" else "N/A",
                        "posted_date": "Recent",
                        "deadline": "See official posting",
                        "is_verified": True,
                        "source": f"{comp} Official Careers (Lever)",
                        "apply_url": url,
                        "required_skills": _extract_skills(title, [str(cats.get("team") or "")], desc),
                        "description_snippet": _strip_html(desc) or f"{title} at {comp} ({loc}).",
                        "last_updated": fetched_at,
                    }
                )
        except Exception:
            pass
        return out

    _SR_COMPANIES: tuple[tuple[str, str], ...] = (
        ("BoschGroup", "Bosch"),
        ("NielsenIQ", "NielsenIQ"),
        ("Experian", "Experian"),
        ("Eurofins", "Eurofins"),
    )

    def _fetch_sr(pair: tuple[str, str]) -> list[dict[str, Any]]:
        slug, comp = pair
        out: list[dict[str, Any]] = []
        try:
            r = requests.get(
                f"https://api.smartrecruiters.com/v1/companies/{slug}/postings?country=in&limit=100",
                timeout=6,
                headers=headers,
            )
            if r.status_code != 200:
                return out
            for j in r.json().get("content", []):
                title = str(j.get("name") or "").strip()
                jid = str(j.get("id") or "").strip()
                if not title or not jid:
                    continue
                loc_obj = j.get("location") or {}
                city = str(loc_obj.get("city") or "").strip()
                loc = f"{city}, India" if city else "India"
                url = f"https://jobs.smartrecruiters.com/{slug}/{jid}"
                exp_label = str((j.get("experienceLevel") or {}).get("label") or "")
                emp_label = str((j.get("typeOfEmployment") or {}).get("label") or "")
                emp_type = _infer_emp_type(title, emp_label)
                out.append(
                    {
                        "external_id": f"sr_{slug}_{jid}",
                        "title": title,
                        "company_name": comp,
                        "company_logo": "",
                        "location": loc,
                        "work_mode": "Remote" if loc_obj.get("remote") else "On-site / Hybrid",
                        "employment_type": emp_type,
                        "experience_level": _infer_experience(title, exp_label, emp_type),
                        "qualification": _infer_qualification(title, exp_label),
                        "sector": "Global MNC",
                        "salary_stipend": "Not disclosed",
                        "duration": "Internship term (see posting)" if emp_type == "Internship" else "N/A",
                        "posted_date": str(j.get("releasedDate") or "")[:10] or "Recent",
                        "deadline": "See official posting",
                        "is_verified": True,
                        "source": f"{comp} Official Careers (SmartRecruiters)",
                        "apply_url": url,
                        "required_skills": _extract_skills(title, [], exp_label),
                        "description_snippet": f"{title} at {comp} ({loc}).",
                        "last_updated": fetched_at,
                    }
                )
        except Exception:
            pass
        return out

    def _fetch_ashby_india(pair: tuple[str, str]) -> list[dict[str, Any]]:
        slug, comp = pair
        out: list[dict[str, Any]] = []
        try:
            r = requests.get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}", timeout=6, headers=headers)
            if r.status_code != 200:
                return out
            for j in r.json().get("jobs", []):
                loc = str(j.get("location") or "").strip()
                if not _is_india_city_or_country(loc):
                    continue
                title = str(j.get("title") or "").strip()
                url = str(j.get("jobUrl") or j.get("applyUrl") or "").strip()
                if not title or not url.startswith("http"):
                    continue
                emp_type = _infer_emp_type(title, str(j.get("employmentType") or ""))
                out.append(
                    {
                        "external_id": f"ashby_{slug}_{j.get('id') or title}",
                        "title": title,
                        "company_name": comp,
                        "company_logo": "",
                        "location": loc if "india" in loc.lower() else f"{loc}, India",
                        "work_mode": "Remote" if j.get("isRemote") else "On-site / Hybrid",
                        "employment_type": emp_type,
                        "experience_level": _infer_experience(title, "", emp_type),
                        "qualification": _infer_qualification(title, ""),
                        "sector": "Global MNC / Data & AI",
                        "salary_stipend": "Not disclosed",
                        "duration": "Internship term (see posting)" if emp_type == "Internship" else "N/A",
                        "posted_date": str(j.get("publishedAt") or "")[:10] or "Recent",
                        "deadline": "See official posting",
                        "is_verified": True,
                        "source": f"{comp} Official Careers (Ashby)",
                        "apply_url": url,
                        "required_skills": _extract_skills(title, [str(j.get("department") or "")], ""),
                        "description_snippet": f"{title} at {comp} ({loc}).",
                        "last_updated": fetched_at,
                    }
                )
        except Exception:
            pass
        return out

    def _fetch_python_org_rss() -> list[dict[str, Any]]:
        import xml.etree.ElementTree as ET
        out: list[dict[str, Any]] = []
        try:
            r = requests.get("https://www.python.org/jobs/feed/rss/", timeout=6, headers=headers)
            if r.status_code != 200:
                return out
            root = ET.fromstring(r.text)
            for item in root.findall(".//item"):
                raw_title = str(item.findtext("title") or "").strip()
                url = str(item.findtext("link") or "").strip()
                desc = str(item.findtext("description") or "")
                if not raw_title or not url.startswith("http"):
                    continue
                if "," in raw_title:
                    role_part, comp_part = raw_title.rsplit(",", 1)
                    title, company = role_part.strip(), comp_part.strip()
                else:
                    title, company = raw_title, "Python.org Employer"
                blob = f"{raw_title} {desc}".lower()
                is_india = _is_india_city_or_country(blob) or "pvt ltd" in blob
                is_worldwide_remote = ("telecommute" in blob or "remote" in blob) and ("worldwide" in blob or "anywhere" in blob or "global" in blob)
                if not (is_india or is_worldwide_remote):
                    continue
                loc = "India" if is_india else "Worldwide Remote (India Eligible)"
                emp_type = _infer_emp_type(title, desc)
                out.append(
                    {
                        "external_id": f"pyorg_{url.rstrip('/').split('/')[-1]}",
                        "title": title,
                        "company_name": company,
                        "company_logo": "",
                        "location": loc,
                        "work_mode": "Remote" if "remote" in blob or "telecommute" in blob else "On-site / Hybrid",
                        "employment_type": emp_type,
                        "experience_level": _infer_experience(title, desc, emp_type),
                        "qualification": _infer_qualification(title, desc),
                        "sector": _infer_org_type(company, title, desc),
                        "salary_stipend": "Not disclosed",
                        "duration": "Internship term (see posting)" if emp_type == "Internship" else "N/A",
                        "posted_date": "Recent",
                        "deadline": "See official posting",
                        "is_verified": True,
                        "source": "Python.org Official Jobs Feed",
                        "apply_url": url,
                        "required_skills": _extract_skills(title, ["Python"], desc),
                        "description_snippet": _strip_html(desc),
                        "last_updated": fetched_at,
                    }
                )
        except Exception:
            pass
        return out

    ats_cnt = 0
    with ThreadPoolExecutor(max_workers=10) as pool:
        futures = (
            [pool.submit(_fetch_gh, b) for b in _GH_BOARDS]
            + [pool.submit(_fetch_lever, b) for b in _LEVER_BOARDS]
            + [pool.submit(_fetch_sr, s) for s in _SR_COMPANIES]
            + [pool.submit(_fetch_ashby_india, ("snowflake", "Snowflake"))]
            + [pool.submit(_fetch_python_org_rss)]
        )
        for fut in futures:
            for item in fut.result():
                if item["external_id"] not in seen_ids:
                    seen_ids.add(item["external_id"])
                    listings.append(item)
                    ats_cnt += 1
    source_status["Official Company ATS & Feeds (India)"] = f"OK ({ats_cnt})"

    # 7. Optional Adzuna India API (credentials strictly from environment variables)
    adz_id = os.environ.get("ADZUNA_APP_ID", "").strip()
    adz_key = os.environ.get("ADZUNA_APP_KEY", "").strip()
    if adz_id and adz_key:
        try:
            resp_adz = requests.get(
                "https://api.adzuna.com/v1/api/jobs/in/search/1",
                params={"app_id": adz_id, "app_key": adz_key, "results_per_page": 30},
                timeout=10,
                headers=headers,
            )
            adz_cnt = 0
            if resp_adz.status_code == 200:
                for item in resp_adz.json().get("results", []):
                    ext_id = f"adzuna_{item.get('id')}"
                    if ext_id in seen_ids:
                        continue
                    title = str(item.get("title", "")).strip()
                    company = str((item.get("company") or {}).get("display_name", "")).strip()
                    url = str(item.get("redirect_url", "")).strip()
                    loc = str((item.get("location") or {}).get("display_name", "India")).strip()
                    if not title or not company or not url:
                        continue
                    seen_ids.add(ext_id)
                    desc = str(item.get("description", ""))
                    emp_type = _infer_emp_type(title, str(item.get("contract_type", "")))
                    smin, smax = item.get("salary_min"), item.get("salary_max")
                    sal = f"₹{int(smin):,}–₹{int(smax):,}/yr" if smin and smax else "Not disclosed"
                    addr_meta = _build_address_info(loc, "On-site")
                    listings.append(
                        {
                            "external_id": ext_id,
                            "title": title,
                            "company_name": company,
                            "company_logo": "",
                            "location": loc if "india" in loc.lower() else f"{loc}, India",
                            "address_full": addr_meta["address_full"],
                            "address_status": addr_meta["address_status"],
                            "is_explicit_india": True,
                            "work_mode": "Remote" if "remote" in f"{title} {loc}".lower() else "On-site",
                            "employment_type": emp_type,
                            "experience_level": _infer_experience(title, desc, emp_type),
                            "qualification": _infer_qualification(title, desc),
                            "sector": _infer_org_type(company, title, desc),
                            "salary_stipend": sal,
                            "duration": "Internship term (see posting)" if emp_type == "Internship" else "N/A",
                            "posted_date": str(item.get("created", ""))[:10] or "Recent",
                            "deadline": "See official posting",
                            "is_verified": True,
                            "source": "Adzuna India API",
                            "apply_url": url,
                            "required_skills": _extract_skills(title, [], desc),
                            "preferred_skills": [],
                            "description_snippet": _strip_html(desc),
                            "full_description": _strip_html(desc, max_len=1200),
                            "responsibilities": _extract_responsibilities(desc),
                            "last_updated": fetched_at,
                        }
                    )
                    adz_cnt += 1
            source_status["Adzuna India API"] = f"OK ({adz_cnt})"
        except Exception as exc:
            source_status["Adzuna India API"] = f"Unavailable ({type(exc).__name__})"
    else:
        source_status["Adzuna India API"] = "Not configured (env ADZUNA_APP_ID/KEY)"

    # Enrich all listings with honest address & full description defaults + deduplicate
    deduped: list[dict[str, Any]] = []
    seen_tc: set[tuple[str, str]] = set()
    for item in listings:
        key_tc = (item["title"].strip().lower(), item["company_name"].strip().lower())
        if key_tc in seen_tc:
            continue
        seen_tc.add(key_tc)
        if "address_full" not in item:
            addr_meta = _build_address_info(item.get("location", ""), item.get("work_mode", "Remote"))
            item["address_full"] = addr_meta["address_full"]
            item["address_status"] = addr_meta["address_status"]
            item["is_explicit_india"] = addr_meta["is_explicit_india"] == "true"
        if "full_description" not in item:
            item["full_description"] = item.get("description_snippet", "")
        if "responsibilities" not in item:
            item["responsibilities"] = []
        if "preferred_skills" not in item:
            item["preferred_skills"] = []
        deduped.append(item)

    return deduped, {"fetched_at": fetched_at, "sources": source_status}


TARGET_INDIA_COMPANIES: list[dict[str, str]] = [
    {"company": "Google", "type": "MNC", "url": "https://www.google.com/about/careers/applications/jobs/results/?location=India"},
    {"company": "Microsoft", "type": "MNC", "url": "https://jobs.careers.microsoft.com/global/en/search?lc=India"},
    {"company": "Amazon", "type": "MNC", "url": "https://www.amazon.jobs/en/locations/india"},
    {"company": "Deloitte", "type": "Consulting / MNC", "url": "https://jobsindia.deloitte.com/"},
    {"company": "Myntra", "type": "Indian E-Commerce", "url": "https://careers.myntra.com/"},
    {"company": "Accenture", "type": "MNC", "url": "https://www.accenture.com/in-en/careers/jobsearch"},
    {"company": "TCS", "type": "Indian MNC", "url": "https://www.tcs.com/careers/india"},
    {"company": "Infosys", "type": "Indian MNC", "url": "https://www.infosys.com/careers/apply.html"},
    {"company": "Wipro", "type": "Indian MNC", "url": "https://careers.wipro.com/"},
    {"company": "IBM India", "type": "MNC", "url": "https://www.ibm.com/in-en/careers/search"},
    {"company": "Capgemini India", "type": "MNC", "url": "https://www.capgemini.com/in-en/careers/"},
    {"company": "Cognizant India", "type": "MNC", "url": "https://careers.cognizant.com/india-en/"},
    {"company": "HCLTech", "type": "Indian MNC", "url": "https://www.hcltech.com/careers"},
    {"company": "Tech Mahindra", "type": "Indian MNC", "url": "https://careers.techmahindra.com/"},
    {"company": "Flipkart", "type": "Indian E-Commerce", "url": "https://www.flipkartcareers.com/#!/joblist"},
    {"company": "Reliance Industries", "type": "Indian Conglomerate", "url": "https://careers.ril.com/"},
]


COMPANY_OPPORTUNITY_DIRECTORY: list[dict[str, Any]] = [
    {"company": "Google", "domain": "google.com", "category": "International MNC", "departments": ["IT / Computer Science", "Science", "Commerce & Management"], "focus": ["Data", "Software", "ML", "AI", "Analytics"], "url": "https://www.google.com/about/careers/applications/"},
    {"company": "Microsoft", "domain": "microsoft.com", "category": "International MNC", "departments": ["IT / Computer Science", "Electrical Engineering", "Science"], "focus": ["Software", "Cloud", "Data", "AI", "Python"], "url": "https://jobs.careers.microsoft.com/"},
    {"company": "Amazon", "domain": "amazon.com", "category": "International MNC", "departments": ["IT / Computer Science", "Commerce & Management", "Mechanical Engineering"], "focus": ["Software", "Data", "Applied Scientist", "Operations", "Business"], "url": "https://www.amazon.jobs/"},
    {"company": "IBM", "domain": "ibm.com", "category": "International MNC", "departments": ["IT / Computer Science", "Science", "Commerce & Management"], "focus": ["Data", "ML", "Cloud", "Software", "Consulting"], "url": "https://www.ibm.com/careers"},
    {"company": "Adobe", "domain": "adobe.com", "category": "International Product", "departments": ["IT / Computer Science", "Science"], "focus": ["Software", "Web", "UI", "Data", "ML"], "url": "https://www.adobe.com/careers.html"},
    {"company": "NVIDIA", "domain": "nvidia.com", "category": "International Product", "departments": ["IT / Computer Science", "Electrical Engineering", "Mechanical Engineering"], "focus": ["AI", "ML", "Hardware", "Python", "Systems"], "url": "https://www.nvidia.com/en-us/about-nvidia/careers/"},
    {"company": "Salesforce", "domain": "salesforce.com", "category": "International Product", "departments": ["IT / Computer Science", "Commerce & Management"], "focus": ["Software", "CRM", "Cloud", "Data", "Business"], "url": "https://careers.salesforce.com/"},
    {"company": "Oracle", "domain": "oracle.com", "category": "International Product", "departments": ["IT / Computer Science", "Commerce & Management"], "focus": ["SQL", "DBMS", "Java", "Cloud", "Software"], "url": "https://careers.oracle.com/"},
    {"company": "SAP", "domain": "sap.com", "category": "International Product", "departments": ["IT / Computer Science", "Commerce & Management"], "focus": ["ERP", "Business", "Analytics", "Software", "Finance"], "url": "https://jobs.sap.com/"},
    {"company": "Accenture", "domain": "accenture.com", "category": "International MNC", "departments": ["IT / Computer Science", "Commerce & Management", "Electrical Engineering"], "focus": ["Consulting", "Analytics", "Software", "Cloud"], "url": "https://www.accenture.com/in-en/careers/jobsearch"},
    {"company": "Deloitte", "domain": "deloitte.com", "category": "International MNC", "departments": ["Commerce & Management", "IT / Computer Science", "Science"], "focus": ["Data Analyst", "Finance", "Accounting", "Consulting", "Business"], "url": "https://jobsindia.deloitte.com/"},
    {"company": "Capgemini", "domain": "capgemini.com", "category": "International MNC", "departments": ["IT / Computer Science", "Mechanical Engineering", "Electrical Engineering"], "focus": ["Software", "Data", "Engineering", "Cloud"], "url": "https://www.capgemini.com/in-en/careers/"},
    {"company": "Cognizant", "domain": "cognizant.com", "category": "International MNC", "departments": ["IT / Computer Science", "Commerce & Management"], "focus": ["Software", "Java", "Python", "Data", "QA"], "url": "https://careers.cognizant.com/india-en/"},
    {"company": "TCS", "domain": "www.tcs.com", "category": "Indian MNC", "departments": ["IT / Computer Science", "Mechanical Engineering", "Electrical Engineering", "Civil Engineering", "Commerce & Management"], "focus": ["Software", "Engineering", "Analytics", "Finance"], "url": "https://www.tcs.com/careers/india"},
    {"company": "Infosys", "domain": "infosys.com", "category": "Indian MNC", "departments": ["IT / Computer Science", "Commerce & Management", "Science"], "focus": ["Software", "Data", "Python", "Java", "Business"], "url": "https://www.infosys.com/careers/apply.html"},
    {"company": "Wipro", "domain": "wipro.com", "category": "Indian MNC", "departments": ["IT / Computer Science", "Electrical Engineering", "Commerce & Management"], "focus": ["Software", "Cloud", "Testing", "Analytics"], "url": "https://careers.wipro.com/"},
    {"company": "HCLTech", "domain": "hcltech.com", "logo_url": "https://icons.duckduckgo.com/ip3/hcltech.com.ico", "category": "Indian MNC", "departments": ["IT / Computer Science", "Electrical Engineering", "Mechanical Engineering"], "focus": ["Software", "Embedded", "Cloud", "Support"], "url": "https://www.hcltech.com/careers"},
    {"company": "Tech Mahindra", "domain": "techmahindra.com", "category": "Indian MNC", "departments": ["IT / Computer Science", "Electrical Engineering", "Mechanical Engineering"], "focus": ["Software", "Telecom", "Engineering", "AI"], "url": "https://careers.techmahindra.com/"},
    {"company": "Flipkart", "domain": "flipkart.com", "category": "Indian Product", "departments": ["IT / Computer Science", "Commerce & Management"], "focus": ["Data", "Software", "Product", "Analytics", "Supply Chain"], "url": "https://www.flipkartcareers.com/#!/joblist"},
    {"company": "Myntra", "domain": "myntra.com", "category": "Indian Product", "departments": ["IT / Computer Science", "Commerce & Management"], "focus": ["Data Science", "Analytics", "Software", "Marketing"], "url": "https://careers.myntra.com/"},
    {"company": "Meesho", "domain": "meesho.com", "category": "Indian Startup / Product", "departments": ["IT / Computer Science", "Commerce & Management"], "focus": ["Data", "Backend", "Analytics", "Growth"], "url": "https://www.meesho.io/jobs"},
    {"company": "Swiggy", "domain": "swiggy.com", "category": "Indian Product", "departments": ["IT / Computer Science", "Commerce & Management"], "focus": ["Data", "Software", "Operations", "Analytics"], "url": "https://careers.swiggy.com/"},
    {"company": "Zomato", "domain": "zomato.com", "category": "Indian Product", "departments": ["IT / Computer Science", "Commerce & Management"], "focus": ["Backend", "Data", "Product", "Marketing"], "url": "https://www.zomato.com/careers"},
    {"company": "Paytm", "domain": "paytm.com", "category": "Indian FinTech", "departments": ["IT / Computer Science", "Commerce & Management"], "focus": ["Finance", "Software", "Data", "Risk"], "url": "https://paytm.com/careers/"},
    {"company": "PhonePe", "domain": "phonepe.com", "category": "Indian FinTech", "departments": ["IT / Computer Science", "Commerce & Management"], "focus": ["Backend", "Data", "Security", "Finance"], "url": "https://www.phonepe.com/careers/"},
    {"company": "Razorpay", "domain": "razorpay.com", "category": "Indian FinTech Startup", "departments": ["IT / Computer Science", "Commerce & Management"], "focus": ["API", "Python", "Data", "FinTech", "Finance"], "url": "https://razorpay.com/jobs/"},
    {"company": "Zoho", "domain": "zoho.com", "category": "Indian Product", "departments": ["IT / Computer Science", "Commerce & Management"], "focus": ["Java", "Web", "SaaS", "Support", "Marketing"], "url": "https://www.zoho.com/careers/"},
    {"company": "Freshworks", "domain": "freshworks.com", "category": "Indian Product", "departments": ["IT / Computer Science", "Commerce & Management"], "focus": ["SaaS", "Software", "Data", "Product"], "url": "https://www.freshworks.com/company/careers/"},
    {"company": "Larsen & Toubro (L&T)", "domain": "larsentoubro.com", "category": "Indian National Core", "departments": ["Civil Engineering", "Mechanical Engineering", "Electrical Engineering"], "focus": ["Civil", "Structural", "Mechanical", "Electrical", "Construction"], "url": "https://www.larsentoubro.com/corporate/careers/"},
    {"company": "Tata Motors", "domain": "tatamotors.com", "category": "Indian National Core", "departments": ["Mechanical Engineering", "Electrical Engineering"], "focus": ["Mechanical", "CAD", "EV", "Manufacturing", "Design"], "url": "https://www.tatamotors.com/careers/"},
    {"company": "Siemens", "domain": "siemens.com", "category": "International Core MNC", "departments": ["Electrical Engineering", "Mechanical Engineering", "IT / Computer Science"], "focus": ["Automation", "PLC", "Power", "CAD", "Software"], "url": "https://jobs.siemens.com/"},
    {"company": "HDFC Bank", "domain": "hdfcbank.com", "category": "Indian Banking & Finance", "departments": ["Commerce & Management", "IT / Computer Science"], "focus": ["Finance", "Accounting", "Analytics", "Banking"], "url": "https://www.hdfcbank.com/personal/about-us/careers"},
]


def _company_logo_url(company_name: str, existing_logo: str = "") -> str:
    """Return verified existing logo URL or reliable Google S2 / DuckDuckGo brand logo."""
    if existing_logo and existing_logo.startswith("http"):
        return existing_logo
    low = company_name.strip().lower()
    for entry in COMPANY_OPPORTUNITY_DIRECTORY:
        if entry["company"].lower() in low or low in entry["company"].lower():
            return entry.get("logo_url") or f"https://www.google.com/s2/favicons?sz=128&domain={entry['domain']}"
    return ""


def fetch_broad_live_opportunities(limit_per_source: int = 35) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Fetch verified live public vacancies across India and international remote/product employers."""
    listings: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    source_status: dict[str, str] = {}
    fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    headers = {"User-Agent": "SkillMap-CareerIntelligence/1.0"}

    # 1. Remotive Public API across tech, data, intern, finance & India
    rem_cnt = 0
    for params in (
        {"category": "data", "limit": 25},
        {"category": "software-dev", "limit": 25},
        {"category": "finance-legal", "limit": 15},
        {"search": "intern", "limit": 25},
        {"search": "india", "limit": 25},
    ):
        try:
            resp = requests.get("https://remotive.com/api/remote-jobs", params=params, timeout=10, headers=headers)
            if resp.status_code == 200:
                for job in resp.json().get("jobs", []):
                    ext_id = f"remotive_{job.get('id')}"
                    if ext_id in seen_ids:
                        continue
                    title = str(job.get("title", "")).strip()
                    company = str(job.get("company_name", "")).strip()
                    url = str(job.get("url", "")).strip()
                    if not title or not company or not url:
                        continue
                    seen_ids.add(ext_id)
                    desc = str(job.get("description", ""))
                    tags = [str(t) for t in (job.get("tags") or [])]
                    emp_type = _infer_emp_type(title, str(job.get("job_type", "")))
                    listings.append(
                        {
                            "external_id": ext_id,
                            "title": title,
                            "company_name": company,
                            "company_logo": _company_logo_url(company, str(job.get("company_logo_url") or job.get("company_logo") or "").strip()),
                            "employment_type": emp_type,
                            "experience_level": _infer_experience(title, desc, emp_type),
                            "posted_date": str(job.get("publication_date", ""))[:10] or "Recent",
                            "source": "Remotive Public API",
                            "apply_url": url,
                            "required_skills": _extract_skills(title, tags, desc),
                            "kind": "Live Vacancy",
                        }
                    )
                    rem_cnt += 1
        except Exception:
            pass
    source_status["Remotive"] = f"OK ({rem_cnt})" if rem_cnt else "Unavailable"

    # 2. RemoteOK Public API
    try:
        resp_rok = requests.get("https://remoteok.com/api", timeout=10, headers=headers)
        rok_cnt = 0
        if resp_rok.status_code == 200:
            for item in [x for x in resp_rok.json()[1:] if isinstance(x, dict)][:limit_per_source]:
                ext_id = f"remoteok_{item.get('id', item.get('slug'))}"
                if ext_id in seen_ids:
                    continue
                title = str(item.get("position", "")).strip()
                company = str(item.get("company", "")).strip()
                url = str(item.get("apply_url") or item.get("url") or "").strip()
                if not title or not company or not url:
                    continue
                seen_ids.add(ext_id)
                desc = str(item.get("description", ""))
                tags = [str(t) for t in (item.get("tags") or [])]
                emp_type = _infer_emp_type(title, tags)
                listings.append(
                    {
                        "external_id": ext_id,
                        "title": title,
                        "company_name": company,
                        "company_logo": _company_logo_url(company, str(item.get("company_logo") or item.get("logo") or "").strip()),
                        "employment_type": emp_type,
                        "experience_level": _infer_experience(title, desc, emp_type),
                        "posted_date": str(item.get("date", ""))[:10] or "Recent",
                        "source": "RemoteOK Public API",
                        "apply_url": url,
                        "required_skills": _extract_skills(title, tags, desc),
                        "kind": "Live Vacancy",
                    }
                )
                rok_cnt += 1
        source_status["RemoteOK"] = f"OK ({rok_cnt})"
    except Exception as exc:
        source_status["RemoteOK"] = f"Unavailable ({type(exc).__name__})"

    # 3. Arbeitnow Public API
    try:
        resp_arb = requests.get("https://www.arbeitnow.com/api/job-board-api", timeout=10, headers=headers)
        arb_cnt = 0
        if resp_arb.status_code == 200:
            for item in resp_arb.json().get("data", [])[:limit_per_source]:
                ext_id = f"arbeitnow_{item.get('slug')}"
                if ext_id in seen_ids:
                    continue
                title = str(item.get("title", "")).strip()
                company = str(item.get("company_name", "")).strip()
                url = str(item.get("url", "")).strip()
                if not title or not company or not url:
                    continue
                seen_ids.add(ext_id)
                desc = str(item.get("description", ""))
                tags = [str(t) for t in (item.get("tags") or [])]
                emp_type = _infer_emp_type(title, item.get("job_types") or [])
                listings.append(
                    {
                        "external_id": ext_id,
                        "title": title,
                        "company_name": company,
                        "company_logo": _company_logo_url(company),
                        "employment_type": emp_type,
                        "experience_level": _infer_experience(title, desc, emp_type),
                        "posted_date": "Recent",
                        "source": "Arbeitnow Public API",
                        "apply_url": url,
                        "required_skills": _extract_skills(title, tags, desc),
                        "kind": "Live Vacancy",
                    }
                )
                arb_cnt += 1
        source_status["Arbeitnow"] = f"OK ({arb_cnt})"
    except Exception as exc:
        source_status["Arbeitnow"] = f"Unavailable ({type(exc).__name__})"

    # Deduplicate by (title, company_name)
    deduped: list[dict[str, Any]] = []
    seen_tc: set[tuple[str, str]] = set()
    for item in listings:
        key_tc = (item["title"].strip().lower(), item["company_name"].strip().lower())
        if key_tc in seen_tc:
            continue
        seen_tc.add(key_tc)
        deduped.append(item)
    return deduped, {"fetched_at": fetched_at, "sources": source_status}


def recommend_opportunities_for_student(
    *,
    live_jobs: list[dict[str, Any]],
    student: dict[str, Any] | None,
    assessment: dict[str, Any] | None,
    manual_skills: list[dict[str, Any]],
    projects: list[dict[str, Any]],
    certificates: list[dict[str, Any]],
    career_recs: list[dict[str, Any]],
    roadmap_progress: dict[str, str] | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """Recommend personalized jobs, internships, and company careers from complete student dashboard data."""
    skill_scores = (assessment.get("skill_scores") or []) if assessment else []
    strong_skills = {s["skill"].lower() for s in skill_scores if float(s["percentage"]) >= 60.0}
    assessed_map = {s["skill"].lower(): float(s["percentage"]) for s in skill_scores}
    manual_set = {m["skill_name"].strip().lower() for m in manual_skills if m.get("skill_name")}
    completed_roadmap = {
        k.replace("skill_", "").lower()
        for k, v in (roadmap_progress or {}).items()
        if v == "Completed"
    }
    proj_blob = " ".join(f"{p.get('title', '')} {p.get('technologies', '')} {p.get('description', '')}" for p in projects).lower()
    cert_blob = " ".join(f"{c.get('certificate_name', '')} {c.get('issuing_organization', '')}" for c in certificates).lower()
    dept_txt = str((student or {}).get("department") or "").strip()
    pref_blob = " ".join(str(x).lower() for x in ((student or {}).get("career_preferences") or []))
    top_roles = [r["role"] for r in career_recs[:3]] if career_recs else ["Graduate Trainee"]
    top_role_tokens = {w.lower() for role in top_roles for w in role.split() if len(w) > 3}

    # 1. Score all live vacancies transparently (student-job fit prioritized over company size)
    scored_live: list[dict[str, Any]] = []
    for job in live_jobs:
        req = list(job.get("required_skills") or [])
        title_low = job["title"].lower()
        matched_cnt = 0
        for sk in req:
            low = sk.lower()
            if (
                any(low in k or k in low for k in strong_skills)
                or any(low in k or k in low for k in manual_set)
                or any(low in k or k in low for k in completed_roadmap)
                or low in proj_blob
                or low in cert_blob
            ):
                matched_cnt += 1

        skill_ratio = (matched_cnt / len(req)) if req else 0.0
        role_hit = any(tok in title_low for tok in top_role_tokens)
        pref_hit = any(w in title_low for w in pref_blob.split() if len(w) > 3)
        proj_hit = any(w in proj_blob for w in title_low.split() if len(w) > 3)
        cert_hit = any(w in cert_blob for w in title_low.split() if len(w) > 3)

        senior_penalty = 30.0 if any(s in title_low for s in ("staff ", "principal ", "director", "vp ", "lead ", "senior ")) else 0.0
        relevance = round(
            max(
                (skill_ratio * 55.0)
                + (20.0 if role_hit else 0.0)
                + (10.0 if pref_hit else 0.0)
                + (8.0 if proj_hit else 0.0)
                + (7.0 if cert_hit else 0.0)
                - senior_penalty,
                0.0,
            ),
            1,
        )

        # Only attach match badge when actual required skills exist & match
        if req and relevance >= 60.0:
            badge = "High Match"
        elif req and relevance >= 35.0:
            badge = "Good Match"
        elif role_hit or proj_hit or cert_hit:
            badge = "Recommended"
        else:
            badge = ""

        scored_live.append(
            {
                "id": job["external_id"],
                "company": job["company_name"],
                "role": job["title"],
                "url": job["apply_url"],
                "logo": job.get("company_logo", ""),
                "badge": badge,
                "kind": "Live Vacancy",
                "is_internship": job.get("employment_type") == "Internship" or "intern" in title_low,
                "score": relevance,
            }
        )

    scored_live.sort(key=lambda x: (-x["score"], x["company"]))

    # 2. Score company directory entries against department, projects, certs, and career recs
    dir_entries: list[dict[str, Any]] = []
    evidence_blob = f"{proj_blob} {cert_blob} {' '.join(strong_skills)} {' '.join(manual_set)} {pref_blob} {' '.join(top_roles).lower()}"
    for comp in COMPANY_OPPORTUNITY_DIRECTORY:
        dept_ok = (not dept_txt) or (dept_txt in comp["departments"])
        focus_hits = sum(1 for f in comp["focus"] if f.lower() in evidence_blob)
        comp_score = (35.0 if dept_ok else 10.0) + min(focus_hits * 12.0, 48.0)

        # Honest career directory track label (never claim a fake job title on a general careers page)
        matched_focus = [f for f in comp["focus"] if f.lower() in evidence_blob]
        track_topics = ", ".join((matched_focus or comp["focus"])[:3])
        logo_url = comp.get("logo_url") or f"https://www.google.com/s2/favicons?sz=128&domain={comp['domain']}"

        dir_entries.append(
            {
                "id": f"dir_{comp['domain']}",
                "company": comp["company"],
                "role": track_topics,
                "url": comp["url"],
                "logo": logo_url,
                "badge": "Careers Directory",
                "kind": "Careers Directory",
                "is_internship": False,
                "score": comp_score,
            }
        )

    dir_entries.sort(key=lambda x: (-x["score"], x["company"]))

    # 3. Partition into 4 non-overlapping sections (never repeat same vacancy/company card)
    used_keys: set[tuple[str, str]] = set()

    def _take(pool: list[dict[str, Any]], limit: int, predicate=None) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for item in pool:
            k = (item["company"].strip().lower(), item["role"].strip().lower())
            if k in used_keys:
                continue
            if predicate and not predicate(item):
                continue
            used_keys.add(k)
            out.append(item)
            if len(out) >= limit:
                break
        return out

    recommended_for_you = _take(scored_live, 5, lambda x: x["score"] >= 40.0)
    if len(recommended_for_you) < 5:
        recommended_for_you.extend(_take(dir_entries, 5 - len(recommended_for_you)))

    best_skill_matches = _take(scored_live, 5, lambda x: x["badge"] in {"High Match", "Good Match"})
    recommended_internships = _take(scored_live, 5, lambda x: x["is_internship"])

    # Fill More Opportunities with remaining diverse live jobs + remaining broad company directory
    more_pool = [x for x in scored_live] + [x for x in dir_entries]
    more_opportunities = _take(more_pool, 12)

    return {
        "recommended_for_you": recommended_for_you,
        "best_skill_matches": best_skill_matches,
        "recommended_internships": recommended_internships,
        "more_opportunities": more_opportunities,
    }


_NON_ENGLISH_OR_GERMAN_TOKENS: tuple[str, ...] = (
    "(m/w/d)", "(w/m/d)", "(m / w / d)", "(d/m/w)", "werkstudent",
    "praktikant", "mitarbeiter", "kaufmann", "beratung", "für ", " und ",
)

_SENIOR_ROLE_TOKENS: tuple[str, ...] = (
    "staff ", "principal", "director", "vp ", "vice president", "head of",
    "chief ", "lead ", "senior ", "sr. ", "sr ", "manager", "architect",
    " iii", " iv", "10+ years", "8+ years", "5+ years",
)

_UNRELATED_NONTECH_TOKENS: tuple[str, ...] = (
    "content reviewer", "account executive", "sales representative",
    "inside sales", "cold caller", "appointment setter", "telecaller",
    "recruiter", "talent acquisition", "office assistant", "executive assistant",
    "virtual assistant", "customer support", "customer service",
    "customer success", "sales & solutions", "deal desk", "cro manager",
    "employee wellness", "regulatory", "account manager",
    "therapist", "counselor", "nurse", "physician", "medical", "clinical",
    "legal ", "attorney", "lawyer", "paralegal", "payroll", "bookkeeper",
    "accounting", "tax ", "audit", "sales associate", "business development",
    "marketing manager", "social media", "copywriter", "content writer",
    "seo ", "recruiting", "people systems", "hris",
    "graphic designer", "product management", "product manager",
    "real estate", "accounts payable", "ar analyst", "product design",
    "business growth", "fp&a", "sales development", "quality management",
)

_SOFT_SKILLS_ONLY: frozenset[str] = frozenset({"communication", "problem solving"})

_TRACK_KEYWORDS: dict[str, tuple[str, ...]] = {
    "data_analytics": (
        "data analyst", "analytics", "business analyst", "bi ", "business intelligence",
        "power bi", "tableau", "research analyst", "data engineer", "reporting",
    ),
    "data_science_ml": (
        "data scien", "machine learning", "ml ", "ml/", "ai ", "ai/", "artificial intelligence",
        "deep learning", "nlp", "llm", "applied scientist", "predictive", "computer vision",
    ),
    "software_python": (
        "python", "software engineer", "software developer", "backend", "api ",
        "django", "flask", "fastapi", "platform engineer", "sde",
    ),
    "web_frontend": (
        "react", "frontend", "front-end", "full stack", "full-stack",
        "javascript", "typescript", "html", "css", "web developer", "ui/ux",
    ),
    "java_backend": ("java ", "java,", "spring boot", "microservices"),
    "cybersecurity": ("security", "soc ", "cyber", "infosec", "penetration"),
}


def _is_clean_student_vacancy(job: dict[str, Any], student: dict[str, Any] | None) -> bool:
    """Filter out non-India, German-language, senior, expired, or unrelated postings."""
    title = str(job.get("title") or "").strip()
    company = str(job.get("company_name") or "").strip()
    url = str(job.get("apply_url") or "").strip()
    loc = str(job.get("location") or "").strip()
    if not title or not company or not url.startswith("http"):
        return False
    if not is_india_eligible_location(loc):
        return False

    t_low = title.lower()
    if any(tok in t_low for tok in _NON_ENGLISH_OR_GERMAN_TOKENS):
        return False
    if any(re.search(rf"\b{re.escape(tok.strip())}\b", t_low) if tok.strip().isalpha() else tok in t_low for tok in _SENIOR_ROLE_TOKENS) or re.search(r"\b([3-9]|1[0-5])\s*[-–+]\s*\d*\s*(?:yrs?|years?)\b", t_low):
        return False
    # Reject US-state or regional-only titles unless India is explicitly mentioned
    if "india" not in t_low and any(
        reg in t_low for reg in ("in pennsylvania", "in texas", "in california", "in florida", "in new york", "emea", "latam", "uk only", "us only")
    ):
        return False

    # Exclude unrelated support/sales/reviewer roles unless student interests explicitly match
    prefs_blob = " ".join(str(x).lower() for x in ((student or {}).get("career_preferences") or []))
    dept_low = str((student or {}).get("department") or "").lower()
    deg_low = str((student or {}).get("degree") or "").lower()
    if any(tok in t_low for tok in _UNRELATED_NONTECH_TOKENS):
        if not any(k in prefs_blob or k in dept_low for k in ("sales", "marketing", "hr", "communication", "operations")):
            return False

    # Reject Commerce/Finance-only qualifications when the student is in IT / CS / Engineering
    is_tech_student = any(k in f"{deg_low} {dept_low}" for k in ("b.tech", "b.e.", "bca", "mca", "computer", "information", "engineering", "it"))
    qual_low = str(job.get("qualification") or "").lower()
    if is_tech_student and ("b.com" in qual_low or "bba" in qual_low or "mba" in qual_low) and "b.tech" not in qual_low:
        return False

    # Exclude stale postings older than 90 days when parseable ISO date is present
    posted = str(job.get("posted_date") or "")[:10]
    if re.match(r"^\d{4}-\d{2}-\d{2}$", posted):
        try:
            dt = datetime.strptime(posted, "%Y-%m-%d").replace(tzinfo=timezone.utc)
            if (datetime.now(timezone.utc) - dt).days > 90:
                return False
        except ValueError:
            pass

    return True


EXPANDED_PRIORITY_MNCS: tuple[str, ...] = (
    # 1. Global Technology & Product-Based Companies
    "google", "microsoft", "amazon", "apple", "meta", "netflix", "adobe", "salesforce",
    "oracle", "ibm", "cisco", "intel", "nvidia", "qualcomm", "dell", "hp",
    "hewlett packard", "lenovo", "samsung", "sap", "servicenow", "intuit", "paypal",
    "ebay", "uber", "airbnb", "linkedin", "atlassian", "vmware", "broadcom", "amd",
    "nokia", "ericsson", "stripe", "twilio", "gitlab", "elastic", "zscaler", "rubrik", "anthropic",
    # 2. Consulting & Professional Services MNCs
    "deloitte", "accenture", "ey", "pwc", "kpmg", "mckinsey", "bcg", "boston consulting",
    "bain", "capgemini", "cgi", "genpact", "exl", "ltimindtree", "ntt data", "dxc", "cognizant",
    # 3. Leading IT & Software Companies
    "tcs", "tata consultancy", "infosys", "wipro", "hcltech", "hcl", "tech mahindra",
    "persistent", "mphasis", "hexaware", "coforge", "birlasoft", "zensar", "kpit",
    "globant", "epam", "thoughtworks",
    # 4. Banking, Finance & FinTech MNCs
    "jpmorgan", "goldman sachs", "morgan stanley", "hsbc", "barclays", "citi",
    "deutsche bank", "wells fargo", "american express", "visa", "mastercard",
    "blackrock", "bloomberg", "fidelity", "fis", "fiserv", "groww", "paytm", "cred",
    # 5. Analytics, Data & AI Companies
    "fractal", "tiger analytics", "mu sigma", "tredence", "quantiphi", "nielseniq",
    "morningstar", "s&p global", "gartner", "moody", "kantar", "zs associates",
    "palantir", "snowflake", "databricks", "sas", "teradata", "informatica",
    "cloudflare", "mongodb",
    # 6. Other Global MNCs
    "siemens", "bosch", "honeywell", "ge", "schneider electric", "philips", "abb",
    "procter & gamble", "unilever", "coca-cola", "pepsico", "walmart", "target",
    "fedex", "dhl",
)


def _is_priority_mnc(company_name: str) -> bool:
    low = (company_name or "").lower()
    return any(re.search(rf"\b{re.escape(m)}\b", low) for m in EXPANDED_PRIORITY_MNCS)


def recommend_live_jobs_and_internships(
    *,
    live_jobs: list[dict[str, Any]],
    student: dict[str, Any] | None,
    assessment: dict[str, Any] | None,
    manual_skills: list[dict[str, Any]],
    projects: list[dict[str, Any]],
    certificates: list[dict[str, Any]],
    career_recs: list[dict[str, Any]],
    roadmap_progress: dict[str, str] | None = None,
    max_per_section: int = 10,
) -> dict[str, list[dict[str, Any]]]:
    """Return strictly up to Top 10 India-eligible Jobs and Top 10 Internships ranked by student suitability."""
    skill_scores = (assessment.get("skill_scores") or []) if assessment else []
    assessed_map = {s["skill"].lower(): float(s["percentage"]) for s in skill_scores}
    sorted_assessed = sorted(assessed_map.items(), key=lambda x: -x[1])
    top_assessed = {k for k, v in sorted_assessed[:4] if v > 0}
    strong_skills = {k for k, v in assessed_map.items() if v >= 50.0} | top_assessed
    manual_set = {m["skill_name"].strip().lower() for m in manual_skills if m.get("skill_name")}
    completed_roadmap = {
        k.replace("skill_", "").lower()
        for k, v in (roadmap_progress or {}).items()
        if v == "Completed"
    }
    proj_blob = " ".join(
        f"{p.get('title', '')} {p.get('technologies', '')} {p.get('description', '')}" for p in projects
    ).lower()
    cert_blob = " ".join(
        f"{c.get('certificate_name', '')} {c.get('issuing_organization', '')}" for c in certificates
    ).lower()
    subjects_blob = str((student or {}).get("subjects_studied") or "").lower()
    dept_low = str((student or {}).get("department") or "").lower()
    pref_blob = " ".join(str(x).lower() for x in ((student or {}).get("career_preferences") or []))
    top_roles = [r["role"] for r in career_recs[:4]] if career_recs else []
    top_role_tokens = {w.lower() for role in top_roles for w in role.split() if len(w) > 3}

    # Detect dominant profile tracks from complete student evidence (Stage 1 filter)
    all_student_evidence = f"{' '.join(strong_skills)} {' '.join(manual_set)} {proj_blob} {cert_blob} {subjects_blob} {pref_blob}".lower()
    active_tracks: set[str] = set()
    if any(k in all_student_evidence for k in ("data analysis", "data analyst", "power bi", "tableau", "sql", "excel", "business analyst", "bi analyst")):
        active_tracks.add("data_analytics")
    if any(k in all_student_evidence for k in ("machine learning", "data science", "data scientist", "deep learning", "nlp", "ai", "ml", "scikit", "tensorflow", "pytorch")):
        active_tracks.add("data_science_ml")
    if any(k in all_student_evidence for k in ("python", "software developer", "software engineer", "backend", "django", "flask")):
        active_tracks.add("software_python")
    if any(k in all_student_evidence for k in ("react", "web & react", "javascript", "html", "css", "frontend", "full stack", "full-stack")):
        active_tracks.add("web_frontend")
    if re.search(r"\bjava\b", all_student_evidence):
        active_tracks.add("java_backend")
    if any(k in all_student_evidence for k in ("cyber", "security", "soc")):
        active_tracks.add("cybersecurity")

    is_data_dominant = ("data_analytics" in active_tracks or "data_science_ml" in active_tracks) and "web_frontend" not in active_tracks

    jobs_pool: list[dict[str, Any]] = []
    internships_pool: list[dict[str, Any]] = []
    seen_keys: set[tuple[str, str]] = set()

    for job in live_jobs:
        if not _is_clean_student_vacancy(job, student):
            continue
        k = (job["company_name"].strip().lower(), job["title"].strip().lower())
        if k in seen_keys:
            continue
        seen_keys.add(k)

        req = list(job.get("required_skills") or [])
        tech_req = [sk for sk in req if sk.lower() not in _SOFT_SKILLS_ONLY]
        title_low = job["title"].lower()
        desc_low = str(job.get("description_snippet") or "").lower()
        posting_blob = f"{title_low} {desc_low} {' '.join(req).lower()}"
        title_and_req = f"{title_low} {' '.join(tech_req).lower()}"

        # STAGE 1: Career Category Relevance Gate (title-first so company boilerplate never causes false matches)
        matched_tracks = {
            trk for trk in active_tracks
            if any(
                (re.search(r"\bjava\b", title_low) if kw.startswith("java") else kw in title_low)
                for kw in _TRACK_KEYWORDS[trk]
            )
        }
        if active_tracks and not matched_tracks:
            # Reject jobs that do not belong to any of the student's relevant career tracks
            continue
        # For Data/ML-dominant students without Web/React evidence, do not recommend pure Frontend/Full-Stack roles
        if is_data_dominant and any(w in title_low for w in ("full-stack", "full stack", "frontend", "front-end", "react")):
            if not any(d in title_low for d in ("python", "data", "ai", "ml", "analytics")):
                continue
        # Exclude specialized low-level/infra/security roles unless student evidence explicitly mentions them
        _SPECIALIZED_INFRA_TOKENS = (
            "cryptography", "linux", "kernel", "firmware", "embedded",
            "site reliability", "sre", "devops", "turso", "rust",
            "kubernetes", "terraform", "blockchain", "solidity", "mainframe",
        )
        if any(re.search(rf"\b{re.escape(tok)}\b", title_low) for tok in _SPECIALIZED_INFRA_TOKENS):
            if not any(re.search(rf"\b{re.escape(tok)}\b", all_student_evidence) for tok in _SPECIALIZED_INFRA_TOKENS):
                continue

        # STAGE 2: Personalized Weighted Match Scoring (100% total)
        # 1) Technical skills match (30%) — never count generic soft skills as technical evidence
        matched_names: list[str] = []
        missing_names: list[str] = []
        tech_matched: list[str] = []
        for sk in req:
            low = sk.lower()
            pat = rf"\b{re.escape(low)}\b"
            is_hit = (
                any(low in a or a in low for a in strong_skills)
                or any(low in m or m in low for m in manual_set)
                or any(low in c or c in low for c in completed_roadmap)
                or bool(re.search(pat, proj_blob))
                or bool(re.search(pat, cert_blob))
                or bool(re.search(pat, subjects_blob))
            )
            if is_hit:
                matched_names.append(sk)
                if low not in _SOFT_SKILLS_ONLY:
                    tech_matched.append(sk)
            else:
                missing_names.append(sk)

        if tech_req:
            tech_skill_pts = (len(tech_matched) / len(tech_req)) * 30.0
            if matched_tracks and not tech_matched and len(tech_req) <= 2:
                # Official ATS title-only postings (e.g. Data Analyst) still get track credit
                tech_skill_pts = 15.0
        elif matched_tracks:
            tech_skill_pts = 20.0
        else:
            tech_skill_pts = 0.0

        # 2) Project relevance (25% when student has projects; handled honestly if 0 projects)
        title_words = [w for w in re.split(r"[^a-z0-9]+", title_low) if len(w) > 2 and w not in {"and", "the", "for", "with", "engineer", "developer", "intern"}]
        has_projects = bool(projects)
        if has_projects:
            proj_hits = sum(1 for w in set(title_words) if w in proj_blob) + sum(1 for s in tech_matched if s.lower() in proj_blob)
            project_pts = min(proj_hits * 8.5, 25.0)
        else:
            project_pts = 0.0

        # 3) Assessment proficiency (15%)
        matched_pcts = [assessed_map[s.lower()] for s in tech_matched if s.lower() in assessed_map]
        if matched_pcts:
            assessment_pts = (sum(matched_pcts) / len(matched_pcts) / 100.0) * 15.0
        elif assessment and tech_matched:
            avg_all = sum(assessed_map.values()) / max(len(assessed_map), 1)
            assessment_pts = (avg_all / 100.0) * 10.0
        else:
            assessment_pts = 0.0

        # 4) Certificate relevance (10% when student has certificates; handled honestly if 0 certs)
        has_certs = bool(certificates)
        if has_certs:
            cert_hits = sum(1 for w in set(title_words) if w in cert_blob) + sum(1 for s in tech_matched if s.lower() in cert_blob)
            cert_pts = min(cert_hits * 5.0, 10.0)
        else:
            cert_pts = 0.0

        # 5) Education & eligibility (10%)
        loc_low = str(job.get("location") or "").lower()
        india_pts = 5.0 if ("india" in loc_low or any(c.lower() in loc_low for c in INDIAN_CITY_COORDS)) else 0.0
        is_intern = job.get("employment_type") == "Internship" or bool(re.search(r"\bintern(ship)?\b", title_low))
        grad_yr = (student or {}).get("graduation_year")
        edu_pts = 5.0 if (
            (grad_yr and int(grad_yr) >= 2026 and (is_intern or job.get("experience_level") in {"Fresher", "No Experience", "0–1 Year"}))
            or any(w in subjects_blob or w in dept_low for w in ("computer", "information", "data", "software", "engineering", "technology"))
        ) else 0.0
        eligibility_pts = india_pts + edu_pts

        # 6) Career interest & top recommendation alignment (10%)
        role_hit = any(tok in title_low for tok in top_role_tokens if tok not in {"developer", "engineer"})
        pref_hit = any(w in posting_blob for w in pref_blob.split() if len(w) > 3)
        has_prefs = bool((student or {}).get("career_preferences"))
        interest_pts = (5.0 if role_hit else 0.0) + (5.0 if pref_hit else 0.0)

        # Normalize honestly over active evidence weights so missing optional portfolio fields don't zero-out valid matches
        active_max = 30.0 + (25.0 if has_projects else 0.0) + (15.0 if assessment else 0.0) + (10.0 if has_certs else 0.0) + 10.0 + (10.0 if has_prefs else 5.0)
        raw_sum = tech_skill_pts + project_pts + assessment_pts + cert_pts + eligibility_pts + interest_pts
        relevance = round(min((raw_sum / max(active_max, 1.0)) * 100.0, 100.0), 1)

        # Strict primary recommendation threshold: >= 60% AND at least 1 technical/track evidence
        if relevance < 60.0 or (not tech_matched and not matched_tracks):
            continue

        badge = "High Match" if relevance >= 80.0 else "Good Match"

        reason_parts: list[str] = []
        if matched_names:
            reason_parts.append(f"Matches your skills ({', '.join(matched_names[:4])})")
        if project_pts > 0 or cert_pts > 0:
            reason_parts.append("backed by your projects/certificates")
        if role_hit:
            reason_parts.append("aligns with your top career recommendation")
        if missing_names:
            reason_parts.append(f"learn {', '.join(missing_names[:3])} to strengthen fit")

        entry = {
            "id": job["external_id"],
            "company": job["company_name"],
            "company_logo": str(job.get("company_logo") or "").strip(),
            "role": job["title"],
            "url": job["apply_url"],
            "badge": badge,
            "score": relevance,
            "matched_skills": matched_names,
            "missing_skills": missing_names,
            "required_skills": req,
            "location": str(job.get("location") or "India").strip(),
            "work_mode": str(job.get("work_mode") or "Remote").strip(),
            "employment_type": "Internship" if is_intern else str(job.get("employment_type") or "Full-time").strip(),
            "experience_level": str(job.get("experience_level") or "Entry Level").strip(),
            "qualification": str(job.get("qualification") or "B.Tech / Graduate").strip(),
            "salary_stipend": str(job.get("salary_stipend") or "Not disclosed").strip(),
            "deadline": str(job.get("deadline") or "See official posting").strip(),
            "posted_date": str(job.get("posted_date") or "Recent").strip(),
            "match_reason": "; ".join(reason_parts) or "Aligned with your academic background and career profile.",
            "source": job.get("source", "Verified Public API"),
            "last_updated": job.get("last_updated", "Recent"),
        }
        if is_intern:
            internships_pool.append(entry)
        else:
            jobs_pool.append(entry)

    def _rank_key(item: dict[str, Any]) -> tuple:
        return (
            -item["score"],
            0 if _is_priority_mnc(item["company"]) else 1,
            0 if item["employment_type"] == "Internship" else 1,
            item["company"],
        )

    jobs_pool.sort(key=_rank_key)
    internships_pool.sort(key=_rank_key)

    # Build a balanced Top 10 mix of Jobs + Internships (reserving up to 3 top internship slots when available)
    top_interns = internships_pool[:3]
    intern_ids = {x["id"] for x in top_interns}
    remaining_slots = max(0, 10 - len(top_interns))
    remaining_pool = [x for x in sorted([*jobs_pool[:max_per_section], *internships_pool[3:max_per_section]], key=_rank_key) if x["id"] not in intern_ids]
    combined_top10 = sorted(
        [*top_interns, *remaining_pool[:remaining_slots]],
        key=_rank_key,
    )[:10]

    return {
        "recommended_jobs": jobs_pool[:max_per_section],
        "recommended_internships": internships_pool[:max_per_section],
        "top_10_opportunities": combined_top10,
    }


def get_official_portal_links(location_label: str, role_or_query: str = "") -> list[dict[str, str]]:
    """Return verified Indian Govt, MNC, Startup, and Private Job/Internship portals."""
    q_role = role_or_query.strip() or "Graduate Fresher"
    q_loc = "India" if location_label in SPECIAL_LOCATION_SCOPES else location_label.strip() or "India"
    q_enc = quote_plus(q_role)
    l_enc = quote_plus(q_loc)
    slug_role = re.sub(r"[^a-z0-9]+", "-", q_role.lower()).strip("-") or "fresher"
    slug_loc = re.sub(r"[^a-z0-9]+", "-", q_loc.lower()).strip("-") or "india"

    return [
        {"name": "National Career Service (NCS)", "portal_type": "Official Government Portal", "category": "Government of India", "description": f"Official Ministry of Labour jobs across MNCs, PSUs, and MSMEs in {q_loc}.", "url": "https://ncs.gov.in/", "search_hint": f"Search '{q_role}' in '{q_loc}'"},
        {"name": "AICTE National Internship Portal", "portal_type": "Official Government Portal", "category": "Government / Academic", "description": "Verified internships across Indian cities, PSUs, and private employers.", "url": "https://internship.aicte-india.org/internships", "search_hint": f"Filter '{q_role}' • '{q_loc}'"},
        {"name": "NATS Apprenticeship Portal", "portal_type": "Official Government Portal", "category": "Government Apprenticeship", "description": "Ministry of Education engineering, diploma & graduate apprenticeships across India.", "url": "https://nats.education.gov.in/", "search_hint": "Browse National Apprenticeship seats"},
        {"name": f"Naukri ({q_loc})", "portal_type": "Indian Job Search Portal", "category": "Indian Job Board (MNC & Private)", "description": f"Naukri India vacancies for '{q_role}' in {q_loc}.", "url": f"https://www.naukri.com/{slug_role}-jobs-in-{slug_loc}", "search_hint": "Opens Naukri search"},
        {"name": f"LinkedIn Jobs ({q_loc})", "portal_type": "Indian Job Search Portal", "category": "MNCs & Private Companies", "description": f"India openings for '{q_role}' in {q_loc}.", "url": f"https://www.linkedin.com/jobs/search/?keywords={q_enc}&location={l_enc}", "search_hint": "Opens LinkedIn India search"},
        {"name": f"Indeed India ({q_loc})", "portal_type": "Indian Job Search Portal", "category": "Private, Startup & MNC", "description": f"Indeed India jobs across employers in {q_loc}.", "url": f"https://in.indeed.com/jobs?q={q_enc}&l={l_enc}", "search_hint": "Opens Indeed India search"},
        {"name": f"Internshala ({q_loc})", "portal_type": "Indian Job Search Portal", "category": "Startups & Private Internships", "description": f"Fresher internships & jobs across startups and SMEs in {q_loc}.", "url": f"https://internshala.com/internships/keywords-{quote_plus(q_role.lower())}/", "search_hint": "Opens Internshala search"},
        {"name": f"Foundit India ({q_loc})", "portal_type": "Indian Job Search Portal", "category": "MNCs & Corporates", "description": f"Foundit (Monster India) listings for '{q_role}' in {q_loc}.", "url": f"https://www.foundit.in/srp/results?query={q_enc}&locations={l_enc}", "search_hint": "Opens Foundit India search"},
        {"name": "Wellfound (Indian Startups)", "portal_type": "Indian Job Search Portal", "category": "Startups", "description": "Startup engineering, analytics, and product roles open in India.", "url": "https://wellfound.com/jobs", "search_hint": "Opens Wellfound India"},
    ]


def compute_top_location_counts(jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for city in TOP_LOCATION_CITIES:
        c_low = city.lower()
        aliases = [k for k, v in CITY_ALIASES.items() if v == city]
        cnt = sum(1 for j in jobs if any(a in str(j.get("location", "")).lower() for a in [c_low, *aliases]))
        rows.append({"City": city, "Listings": cnt})
    return rows


def score_job_for_student(
    job: dict[str, Any],
    *,
    student: dict[str, Any] | None,
    skill_scores: list[dict[str, Any]],
    projects: list[dict[str, Any]],
    selected_city: str = "",
) -> dict[str, Any]:
    """Calculate student-job compatibility from actual assessment scores, skills, and location."""
    score_map = {s["skill"]: float(s["percentage"]) for s in skill_scores}
    project_blob = " ".join(f"{p.get('title', '')} {p.get('technologies', '')}" for p in projects).lower()
    req_skills = list(job.get("required_skills") or [])
    job_loc = str(job.get("location", "")).lower()
    dist_km = compute_city_distance_km(selected_city, job_loc) if (selected_city and selected_city not in SPECIAL_LOCATION_SCOPES) else None

    if not req_skills:
        enriched = dict(job)
        enriched["match_pct"] = None
        enriched["match_category"] = "Match Not Available"
        enriched["matched_skills"] = []
        enriched["missing_skills"] = []
        enriched["match_reason"] = "Specific technical skill requirements were not listed in this posting; review full details on the original portal."
        enriched["recommended_improvement"] = "Open the original posting to verify exact tool & skill expectations."
        enriched["distance_km"] = dist_km
        return enriched

    matched_skills: list[str] = []
    missing_skills: list[str] = []
    skill_points: list[float] = []

    for sk in req_skills:
        low = sk.lower()
        matched_pct = None
        for k, v in score_map.items():
            if low in k.lower() or k.lower() in low:
                matched_pct = v
                break
        if matched_pct is not None:
            if matched_pct >= 50.0:
                matched_skills.append(sk)
            else:
                missing_skills.append(sk)
            skill_points.append(min(matched_pct / 75.0, 1.0))
        elif low in project_blob:
            matched_skills.append(sk)
            skill_points.append(0.85)
        else:
            missing_skills.append(sk)
            skill_points.append(0.35)

    skill_score = (sum(skill_points) / len(skill_points)) * 100.0 if skill_points else 55.0

    exp = str(job.get("experience_level", "")).lower()
    exp_score = 100.0 if exp in {"fresher", "no experience", "0–1 year"} else 75.0

    # Department / degree / career-interest bonus (deterministic)
    dept_txt = str((student or {}).get("department") or "").lower()
    interests_list = [str(i).lower() for i in ((student or {}).get("career_preferences") or [])]
    job_blob = f"{job.get('title', '')} {' '.join(req_skills)}".lower()
    interest_hit = any(any(w in job_blob for w in pref.split() if len(w) > 3) for pref in interests_list)
    dept_hit = any(w in job_blob for w in dept_txt.split() if len(w) > 3)
    profile_bonus = 5.0 if (interest_hit or dept_hit) else 0.0

    job_loc = str(job.get("location", "")).lower()
    dist_km = compute_city_distance_km(selected_city, job_loc) if (selected_city and selected_city not in SPECIAL_LOCATION_SCOPES) else None
    if selected_city in SPECIAL_LOCATION_SCOPES:
        loc_score = 90.0
    elif selected_city and selected_city.lower() in job_loc:
        loc_score = 100.0
    elif dist_km is not None and dist_km <= 280.0:
        loc_score = 90.0
    else:
        loc_score = 80.0

    final_pct = round(min(0.70 * skill_score + 0.15 * exp_score + 0.15 * loc_score + profile_bonus, 100.0), 1)
    category = "Excellent Match" if final_pct >= 75.0 else ("Good Match" if final_pct >= 50.0 else "Partial Match")
    eligibility = "Eligible (Fresher / Entry)" if exp in {"fresher", "no experience", "0–1 year"} else f"Check Experience ({job.get('experience_level')})"
    reason = (
        f"Matches {', '.join(matched_skills)} from your assessment & projects."
        if matched_skills
        else f"Requires {', '.join(req_skills[:3])}; open to applicants in India."
    )
    rec_imp = (
        f"Improve {', '.join(missing_skills[:3])} to boost your compatibility."
        if missing_skills
        else "All listed required skills align with your profile!"
    )

    enriched = dict(job)
    enriched["match_pct"] = final_pct
    enriched["match_category"] = category
    enriched["eligibility"] = eligibility
    enriched["matched_skills"] = matched_skills
    enriched["missing_skills"] = missing_skills
    enriched["match_reason"] = reason
    enriched["recommended_improvement"] = rec_imp
    enriched["distance_km"] = dist_km
    return enriched
