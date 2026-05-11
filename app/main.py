from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pymongo.database import Database
from pymongo import DESCENDING
from pymongo import ReturnDocument

from .database import get_db
from .models import (
    FamilyModel,
    AssetModel,
    SubmissionModel,
    ActivityModel,
    SubmissionStatus,
)


app = FastAPI(title="AIMPLIFY API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MEDIA_DIR = Path(__file__).resolve().parent.parent / "media"
MEDIA_DIR.mkdir(exist_ok=True)
app.mount("/media", StaticFiles(directory=str(MEDIA_DIR)), name="media")


@app.get("/health")
async def healthcheck() -> dict:
    return {"ok": True}


@app.get("/api/bootstrap")
async def get_bootstrap(db: Database = Depends(get_db)) -> dict:
    families = await db.families.find({}, {"_id": 0}).to_list(length=200)
    assets = await db.assets.find({}, {"_id": 0}).to_list(length=2000)
    submissions = await db.submissions.find({}, {"_id": 0}).sort("createdAt", DESCENDING).to_list(length=500)
    activity = await db.activity.find({}, {"_id": 0}).sort("createdAt", DESCENDING).to_list(length=200)
    return {
        "families": {f["key"]: f for f in families},
        "assets": assets,
        "submissions": submissions,
        "activity": activity,
    }


@app.get("/api/families")
async def list_families(db: Database = Depends(get_db)) -> list[dict]:
    return await db.families.find({}, {"_id": 0}).to_list(length=200)


@app.get("/api/assets")
async def list_assets(
    family: str | None = Query(None),
    clouds: list[str] = Query(default=[]),
    maturity: list[str] = Query(default=[]),
    demo_ready: bool | None = Query(None),
    q: str | None = Query(None),
    db: Database = Depends(get_db),
) -> list[dict]:
    query: dict = {}
    if family and family != "all":
        query["family"] = family
    if clouds:
        query["clouds"] = {"$in": clouds}
    if maturity:
        query["maturity"] = {"$in": maturity}
    if demo_ready is not None:
        query["demoReady"] = demo_ready
    if q:
        query["$or"] = [
            {"name": {"$regex": q, "$options": "i"}},
            {"desc": {"$regex": q, "$options": "i"}},
            {"id": {"$regex": q, "$options": "i"}},
            {"solution": {"$regex": q, "$options": "i"}},
            {"tags": {"$elemMatch": {"$regex": q, "$options": "i"}}},
        ]
    return await db.assets.find(query, {"_id": 0}).to_list(length=2000)


@app.get("/api/assets/{asset_id}")
async def get_asset(asset_id: str, db: Database = Depends(get_db)) -> dict:
    asset = await db.assets.find_one({"id": asset_id}, {"_id": 0})
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    return asset


@app.get("/api/submissions")
async def list_submissions(
    status: SubmissionStatus | None = Query(None),
    db: Database = Depends(get_db),
) -> list[dict]:
    query = {"status": status} if status else {}
    return await db.submissions.find(query, {"_id": 0}).sort("createdAt", DESCENDING).to_list(length=1000)


@app.post("/api/submissions", status_code=201)
async def create_submission(payload: dict, db: Database = Depends(get_db)) -> dict:
    existing_count = await db.submissions.count_documents({})
    submission_id = f"SUB-{str(existing_count + 42).zfill(3)}"
    doc = SubmissionModel(
        id=submission_id,
        name=payload["name"].strip(),
        submitter=payload.get("submitter", "Platform User"),
        submitterInit=payload.get("submitterInit", "PU"),
        date=datetime.now().strftime("%b %d"),
        family=payload["family"],
        desc=payload["desc"].strip(),
        status="ai-review",
        aiScore=0,
        aiFindings=[],
        govReviewer=None,
        govNotes="",
    ).model_dump()
    await db.submissions.insert_one(doc)
    return doc


@app.put("/api/submissions/{submission_id}/status")
async def update_submission_status(
    submission_id: str, payload: dict, db: Database = Depends(get_db)
) -> dict:
    status = payload.get("status")
    if status not in {"ai-review", "remediation", "governance", "approved"}:
        raise HTTPException(status_code=400, detail="Invalid status")
    result = await db.submissions.find_one_and_update(
        {"id": submission_id},
        {"$set": {"status": status, "govReviewer": payload.get("govReviewer"), "govNotes": payload.get("govNotes", "")}},
        projection={"_id": 0},
        return_document=ReturnDocument.AFTER,
    )
    if not result:
        raise HTTPException(status_code=404, detail="Submission not found")
    return result

