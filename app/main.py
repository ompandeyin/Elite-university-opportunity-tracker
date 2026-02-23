import json
import asyncio
from datetime import datetime

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.exc import IntegrityError

from app.db import ExtractedData, get_session_maker
from app.settings import config
from app.sources import SOURCES
from app.scraper import scrape_one


app = FastAPI(title="Elite University Opportunity Tracker")
templates = Jinja2Templates(directory="app/templates")

SessionLocal = get_session_maker(config.DB_URL)

LAST_RUN = {"time": None, "saved": 0, "errors": 0, "skipped": 0}


@app.get("/ping")
def ping():
    return {"status": "running"}


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    db = SessionLocal()
    try:
        total_records = db.query(ExtractedData).count()
        universities = sorted({s["university"] for s in SOURCES})
    finally:
        db.close()

    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "title": "Dashboard • Elite University Tracker",
            "universities": universities,
            "record_count": total_records,
            "last_run": LAST_RUN
        }
    )


@app.get("/university/{name}", response_class=HTMLResponse)
def university_page(name: str, request: Request):
    db = SessionLocal()
    try:
        rows = (
            db.query(ExtractedData)
            .filter(ExtractedData.university == name)
            .order_by(ExtractedData.extracted_at.desc())
            .limit(50)
            .all()
        )

        data = []
        for r in rows:
            try:
                parsed = json.loads(r.data_json)
            except Exception:
                parsed = {"raw": r.data_json}

            data.append({
                "page_type": r.page_type,
                "url": r.url,
                "extracted_at": r.extracted_at.strftime("%Y-%m-%d %H:%M:%S"),
                "data": parsed
            })

        return templates.TemplateResponse(
            "university.html",
            {
                "request": request,
                "title": f"{name} • Elite Tracker",
                "university": name,
                "records": data
            }
        )
    finally:
        db.close()


@app.get("/run-university/{name}")
def run_university(name: str):
    uni_sources = [
        s for s in SOURCES if s["university"].lower() == name.lower()
    ]

    async def scrape_all():
        results = []
        for src in uni_sources:
            try:
                results.append(await scrape_one(src))
            except Exception as e:
                results.append({
                    "error": str(e),
                    "url": src["url"],
                    "page_type": src["page_type"]
                })
        return results

    results = asyncio.run(scrape_all())

    db = SessionLocal()
    saved = 0
    errors = 0
    skipped = 0

    try:
        for r in results:
            if "error" in r:
                errors += 1
                continue

            row = ExtractedData(
                university=r["university"],
                page_type=r["page_type"],
                url=r["url"],
                extracted_at=datetime.utcnow(),
                content_hash=r["hash"],
                data_json=r["data_json"]
            )

            db.add(row)

            try:
                db.commit()
                saved += 1
            except IntegrityError:
                db.rollback()
                skipped += 1

        LAST_RUN["time"] = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        LAST_RUN["saved"] = saved
        LAST_RUN["errors"] = errors
        LAST_RUN["skipped"] = skipped

        return {
            "university": name,
            "saved": saved,
            "errors": errors,
            "skipped_duplicates": skipped
        }

    finally:
        db.close()


@app.get("/api/latest")
def api_latest(limit: int = 50):
    db = SessionLocal()
    try:
        rows = (
            db.query(ExtractedData)
            .order_by(ExtractedData.extracted_at.desc())
            .limit(limit)
            .all()
        )

        return [
            {
                "university": r.university,
                "page_type": r.page_type,
                "url": r.url,
                "extracted_at": r.extracted_at.isoformat(),
                "data": json.loads(r.data_json)
            }
            for r in rows
        ]
    finally:
        db.close()


# -------------------------
# Simple InCoScore Feature
# -------------------------

@app.post("/calculate-incoscore")
def calculate_incoscore(hackathons: int, internships: int, papers: int):
    """
    Simple ranking formula:
    Hackathon = 10 points
    Internship = 20 points
    Research Paper = 25 points
    """
    score = (hackathons * 10) + (internships * 20) + (papers * 25)

    return {
        "InCoScore": score,
        "breakdown": {
            "hackathon_points": hackathons * 10,
            "internship_points": internships * 20,
            "paper_points": papers * 25
        }
    }