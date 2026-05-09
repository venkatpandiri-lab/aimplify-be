#!/usr/bin/env python3
"""
Upsert one or more assets into MongoDB collection `assets`.

Recommended: paste a full asset object (see seed_data.py) into JSON.

  Single asset:
    python add_asset.py --json my_asset.json

  Batch (JSON array):
    python add_asset.py --json assets_batch.json

Quick minimal CLI (fills sensible defaults for empty fields):

  python add_asset.py \\
    --id NEW-001 --name "Example" --family forge --category "QE" \\
    --clouds gcp aws --maturity validated --effort medium --demo-ready \\
    --solution "Forge QE" --owner "Jane Doe" --owner-init JD \\
    --desc "Short summary" --long-desc "Longer text."

Env:
  MONGODB_URI (default mongodb://localhost:27017)
  MONGODB_DB   (default aimplify)
"""

from __future__ import annotations

import mongo_env  # noqa: F401 — loads backend/.env

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pymongo import MongoClient

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DB = os.getenv("MONGODB_DB", "aimplify")

ASSET_KEYS_REQUIRED = frozenset({
    "id",
    "name",
    "family",
    "category",
    "clouds",
    "maturity",
    "effort",
    "demoReady",
    "solution",
    "owner",
    "ownerInit",
    "desc",
    "longDesc",
    "architecture",
    "archColors",
    "quickStart",
    "prerequisites",
    "dependencies",
    "stats",
    "changelog",
    "tags",
})


def now_ts() -> datetime:
    return datetime.now(timezone.utc)


def validate_asset(doc: dict[str, Any], context: str) -> None:
    missing = sorted(ASSET_KEYS_REQUIRED - doc.keys())
    if missing:
        raise SystemExit(f"{context}: missing keys {missing}")
    extra = set(doc.keys()) - ASSET_KEYS_REQUIRED - {"createdAt", "updatedAt"}
    if extra:
        raise SystemExit(f"{context}: unknown keys {sorted(extra)}")


def load_assets_from_json(path: Path) -> list[dict]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        validate_asset(raw, path.name)
        return [raw]
    if isinstance(raw, list):
        out = []
        for i, item in enumerate(raw):
            if not isinstance(item, dict):
                raise SystemExit(f"{path.name}: items must be objects, bad index {i}")
            validate_asset(item, f"{path.name}[{i}]")
            out.append(item)
        return out
    raise SystemExit("--json root must be an object or array of objects")


def default_asset_shell() -> dict[str, Any]:
    return {
        "architecture": ["Step A", "Step B"],
        "archColors": ["blue", "purple"],
        "quickStart": "echo Configure me",
        "prerequisites": [{"name": "TBD", "done": False}],
        "dependencies": [],
        "stats": {"deployments": 0, "demos": 0, "projects": 0, "satisfaction": 0},
        "changelog": [],
        "tags": [],
    }


def upsert_assets(db, docs: list[dict]) -> None:
    coll = db.assets
    for doc in docs:
        aid = doc["id"]
        now = now_ts()
        prev = coll.find_one({"id": aid}, projection={"createdAt": 1})
        created = prev.get("createdAt") if prev else now
        payload = {**doc, "createdAt": created, "updatedAt": now}
        coll.update_one({"id": aid}, {"$set": payload}, upsert=True)
        print(f"Upserted asset id={aid!r} family={doc['family']!r}")


def main() -> None:
    p = argparse.ArgumentParser(description="Add or update asset document(s).")
    p.add_argument("--json", type=Path, help="JSON file with one asset object or array of assets")
    p.add_argument("--id", help="Asset id, e.g. ATL-010")
    p.add_argument("--name", help="Name")
    p.add_argument("--family", help="Family key matching families.key")
    p.add_argument("--category", help="Category label")
    p.add_argument(
        "--clouds",
        nargs="+",
        choices=["aws", "gcp", "azure"],
        help="Supported clouds",
    )
    p.add_argument(
        "--maturity",
        choices=["experimental", "validated", "battle-tested"],
    )
    p.add_argument("--effort", choices=["low", "medium", "high"])
    p.add_argument("--demo-ready", action=argparse.BooleanOptionalAction, default=False)
    p.add_argument("--solution", help="Signature solution title line")
    p.add_argument("--owner", help="Owner display name")
    p.add_argument("--owner-init", help="Two-letter initials")
    p.add_argument("--desc", help="Short description")
    p.add_argument("--long-desc", help="Long description")
    args = p.parse_args()

    if args.json:
        docs = load_assets_from_json(args.json)
    else:
        required_cli = [
            args.id,
            args.name,
            args.family,
            args.category,
            args.clouds,
            args.maturity,
            args.effort,
            args.solution,
            args.owner,
            args.owner_init,
            args.desc,
            args.long_desc,
        ]
        if not all(required_cli):
            p.error("Provide --json FILE or all CLI flags for quick add (--id ... --long-desc)")
        shell = default_asset_shell()
        doc = {
            "id": args.id,
            "name": args.name,
            "family": args.family,
            "category": args.category,
            "clouds": list(args.clouds),
            "maturity": args.maturity,
            "effort": args.effort,
            "demoReady": bool(args.demo_ready),
            "solution": args.solution,
            "owner": args.owner,
            "ownerInit": args.owner_init,
            "desc": args.desc,
            "longDesc": args.long_desc,
            **shell,
        }
        validate_asset(doc, "CLI asset")
        docs = [doc]

    client = MongoClient(MONGODB_URI)
    db = client[MONGODB_DB]
    upsert_assets(db, docs)
    print(f"Done. database={MONGODB_DB!r}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
