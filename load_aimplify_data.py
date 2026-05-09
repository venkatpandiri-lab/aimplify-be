"""
Load AIMPLIFY_data.xlsx (or aimplify_data.xlsx) into MongoDB Atlas.

Two workbook layouts are supported:

1) One sheet per collection (names: families, assets, submissions, activity — case-insensitive).
   Header row = Mongo field names; JSON text allowed in cells for nested values.

2) AIMPLIFY asset template (e.g. single Sheet1): columns such as Asset Id, Platform Family,
   Asset Short Description, … Instruction / legend rows (Asset Id containing "e.g.") are skipped.

If named collection sheets produce at least one row, those results are used. Otherwise the script
looks for the asset template on any sheet.

Before inserting, all four collections (families, assets, submissions, activity) are emptied, then
filled from the workbook. When the workbook has no rows for families, submissions, or activity,
defaults defined in this file are used (same five platform families as the original seed).
"""
import copy
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import mongo_env  # noqa: F401 — loads backend/.env

import pandas as pd
from pymongo import MongoClient


MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DB = os.getenv("MONGODB_DB", "aimplify")

def default_xlsx_path() -> Path:
    """Prefer the workbook name used in-repo; fall back to older default spellings."""
    parent = Path(__file__).resolve().parent
    for name in ("AIMPLIFY_data.xlsx", "aimplify_data.xlsx", "amplify_data.xlsx"):
        p = parent / name
        if p.is_file():
            return p
    return parent / "AIMPLIFY_data.xlsx"


COLLECTION_SHEETS = ("families", "assets", "submissions", "activity")

ALLOWED_FAMILIES = frozenset({"atlas", "forge", "relay", "sentinel", "nexus"})

ASSET_TEMPLATE_MARKERS = frozenset({"Asset Id", "Platform Family"})

DEFAULT_FAMILIES = [
    {
        "key": "atlas",
        "name": "Atlas",
        "tagline": "Data & Context Platform",
        "color": "#0EA5E9",
        "bg": "#F0F9FF",
        "longDesc": "Atlas is the data foundation for AI readiness and trusted enterprise context.",
        "solutions": [
            "Foundation Sprint — 4-week data readiness assessment and remediation",
            "AI Ready Data Estate — Semantic layer and retrieval infrastructure",
        ],
        "useCases": [
            "Data scattered across systems blocks RAG quality",
            "Enterprise needs AI-ready warehouse modernization",
        ],
        "dependsOn": ["Sentinel for governance and compliance"],
        "enables": ["Relay agents with grounded context"],
    },
    {
        "key": "forge",
        "name": "Forge",
        "tagline": "AI-Native Engineering Platform",
        "color": "#F59E0B",
        "bg": "#FFFBEB",
        "longDesc": "Forge accelerates software delivery with measurable AI-assisted engineering outcomes.",
        "solutions": [
            "Engineering Productivity Office — Prompt libraries and velocity benchmarks",
            "QE Intelligence — AI testing and eval harness",
        ],
        "useCases": [
            "Measure AI impact on development productivity",
            "Modernize legacy monoliths with AI support",
        ],
        "dependsOn": ["Sentinel guardrails"],
        "enables": ["Faster delivery of Relay and Atlas initiatives"],
    },
    {
        "key": "relay",
        "name": "Relay",
        "tagline": "Workflow & Agent Platform",
        "color": "#8B5CF6",
        "bg": "#F5F3FF",
        "longDesc": "Relay delivers KPI-driven business agents with short time to value.",
        "solutions": [
            "Customer Care Studio — Contact center assist and disposition AI",
            "Document Intelligence — OCR + LLM extraction",
        ],
        "useCases": [
            "Reduce support handle time with agent assist",
            "Extract insights from large document corpora",
        ],
        "dependsOn": ["Atlas", "Sentinel", "Nexus"],
        "enables": ["Recurring managed operations engagements"],
    },
    {
        "key": "sentinel",
        "name": "Sentinel",
        "tagline": "Governed Runtime & Managed AI Ops",
        "color": "#EF4444",
        "bg": "#FEF2F2",
        "longDesc": "Sentinel provides governance, security, observability, and managed AI operations.",
        "solutions": [
            "Governance Office — Security guardrails and compliance middleware",
            "Cost & Reliability Control — Drift and token observability",
        ],
        "useCases": [
            "Need production-grade guardrails before launch",
            "Need managed operations for enterprise AI systems",
        ],
        "dependsOn": ["None"],
        "enables": ["Production readiness for every deployment"],
    },
    {
        "key": "nexus",
        "name": "Nexus",
        "tagline": "Shared Platform Infrastructure",
        "color": "#6B7280",
        "bg": "#F9FAFB",
        "longDesc": "Nexus contains cross-cutting infrastructure and multi-agent patterns used by all families.",
        "solutions": [
            "Multi-Agent Orchestration — Supervisor and swarm patterns",
            "Shared State Management — Redis-based memory patterns",
        ],
        "useCases": [
            "Coordinate multiple agents in one workflow",
            "Standardize infra templates across teams",
        ],
        "dependsOn": ["Sentinel"],
        "enables": ["Complex enterprise agentic systems"],
    },
]

DEFAULT_SUBMISSIONS = [
    {
        "id": "SUB-041",
        "name": "Slack Workflow Automator",
        "submitter": "Abhilash Vantaram",
        "submitterInit": "AM",
        "date": "Apr 12",
        "family": "relay",
        "desc": "AI agent automating Slack workflows.",
        "status": "ai-review",
        "aiScore": 72,
        "aiFindings": [
            {"category": "Security", "status": "fail", "detail": "No input sanitization"},
            {"category": "Docs", "status": "pass", "detail": "README present"},
        ],
        "govReviewer": None,
        "govNotes": "",
    },
    {
        "id": "SUB-041",
        "name": "AI Workflow Automator",
        "submitter": "Pratyoosh Patel",
        "submitterInit": "AM",
        "date": "Apr 20",
        "family": "relay",
        "desc": "AI agent automating data workflows.",
        "status": "ai-review",
        "aiScore": 72,
        "aiFindings": [
            {"category": "Security", "status": "fail", "detail": "No input sanitization"},
            {"category": "Docs", "status": "pass", "detail": "README present"},
        ],
        "govReviewer": None,
        "govNotes": "",
    }
]

DEFAULT_ACTIVITY = [
    {"who": "Manik", "action": "promoted IT Ops Agent to", "what": "Validated", "time": "2h ago", "color": "#22C55E"},
    {"who": "Abhilash", "action": "submitted", "what": "PDF Contract Analyzer", "time": "4h ago", "color": "#8B5CF6"},
    {"who": "Pratyoosh", "action": "submitted", "what": "DB Health check", "time": "4h ago", "color": "#8B5CF6"},
    {"who": "Venkat", "action": "submitted", "what": "ML Model Training", "time": "4h ago", "color": "#8B5CF6"},
]


def with_timestamps(items):
    now = datetime.now(timezone.utc)
    return [{**item, "createdAt": now, "updatedAt": now} for item in items]


def _maybe_parse_json_string(s: str):
    t = s.strip()
    if len(t) >= 2 and ((t[0] == "{" and t[-1] == "}") or (t[0] == "[" and t[-1] == "]")):
        try:
            return json.loads(t)
        except json.JSONDecodeError:
            return s
    return s


def cell_to_python(v):
    if v is None:
        return None
    try:
        if pd.isna(v):
            return None
    except (TypeError, ValueError):
        pass
    if hasattr(v, "item"):  # numpy scalar
        try:
            v = v.item()
        except Exception:
            pass
    if isinstance(v, str):
        return _maybe_parse_json_string(v)
    if isinstance(v, datetime):
        if v.tzinfo is None:
            return v.replace(tzinfo=timezone.utc)
        return v
    return v


def looks_like_asset_template(df: pd.DataFrame) -> bool:
    cols = {str(c).strip() for c in df.columns}
    return ASSET_TEMPLATE_MARKERS.issubset(cols)


def _is_na(v) -> bool:
    if v is None:
        return True
    try:
        return bool(pd.isna(v))
    except (TypeError, ValueError):
        return False


def _cell_str(v) -> str:
    if _is_na(v):
        return ""
    if isinstance(v, str):
        return v.strip()
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v).strip()


def _split_cell_list(v, pattern: str = r"[,;\n|]+") -> list[str]:
    s = _cell_str(v)
    if not s:
        return []
    parts = re.split(pattern, s)
    return [p.strip() for p in parts if p.strip()]


def _architecture_steps(v) -> list[str]:
    s = _cell_str(v)
    if not s:
        return []
    parts = re.split(r"(?:-->|\u2192|\u2794|[/]|;|\n)+", s)
    out = [p.strip() for p in parts if p.strip()]
    return out if out else _split_cell_list(v)


def _clouds_from_cell(v) -> list[str]:
    raw = _split_cell_list(v)
    out: list[str] = []
    blob = " ".join(raw).lower()
    if "aws" in blob or "amazon" in blob:
        out.append("aws")
    if "gcp" in blob or "google cloud" in blob:
        out.append("gcp")
    if "azure" in blob:
        out.append("azure")
    return out


def _parse_demo_ready(v) -> bool:
    if _is_na(v):
        return False
    if isinstance(v, bool):
        return v
    return _cell_str(v).lower() in ("yes", "y", "true", "1")


def _normalize_family(v) -> str:
    s = _cell_str(v).lower()
    if s in ALLOWED_FAMILIES:
        return s
    for key in ALLOWED_FAMILIES:
        if key in s:
            return key
    return "atlas"


def _normalize_maturity(v) -> str:
    s = _cell_str(v).lower().replace(" ", "-")
    if s in ("experimental", "validated", "battle-tested", "battle_tested"):
        return "battle-tested" if "battle" in s else s.replace("_", "-")
    if "battle" in s:
        return "battle-tested"
    if "valid" in s:
        return "validated"
    if "experiment" in s:
        return "experimental"
    return "experimental"


def _normalize_effort(v) -> str:
    s = _cell_str(v).lower()
    if s in ("low", "medium", "high"):
        return s
    if "low" in s:
        return "low"
    if "high" in s:
        return "high"
    return "medium"


def _owner_initials(owner: str) -> str:
    o = _cell_str(owner)
    if not o:
        return ""
    parts = o.split()
    if len(parts) >= 2:
        try:
            return (parts[0][0] + parts[1][0]).upper()
        except IndexError:
            return ""
    return o[:2].upper() if len(o) >= 2 else o.upper()


def _parse_prerequisites(v) -> list[dict]:
    parts = _split_cell_list(v)
    return [{"name": p, "done": True} for p in parts]


def _int_or_zero(v) -> int:
    if _is_na(v):
        return 0
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return 0


def _is_instruction_asset_id(v) -> bool:
    if _is_na(v):
        return True
    s = _cell_str(v)
    if not s:
        return True
    low = s.lower()
    return "e.g." in low or "autogenerated" in low


def dataframe_to_asset_docs(df: pd.DataFrame) -> list[dict]:
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    docs: list[dict] = []
    for _, row in df.iterrows():
        aid = row.get("Asset Id")
        if _is_instruction_asset_id(aid):
            continue
        name = _cell_str(row.get("Asset Name"))
        if not name:
            name = _cell_str(row.get("Asset Name.1"))
        if not name:
            continue

        qs_parts = []
        for label, col in (
            ("Quick start", "Asset Quick Start Guide"),
            ("Repo", "Repo Url"),
            ("Demo", "Demo Url"),
            ("Deploy guide", "Deploy Guide Url / Attachment"),
        ):
            chunk = _cell_str(row.get(col))
            if chunk:
                qs_parts.append(f"{label}: {chunk}" if label != "Quick start" else chunk)
        quick_start = "\n".join(qs_parts)

        stats = {
            "deployments": _int_or_zero(row.get("Stats Deployment Count")),
            "demos": _int_or_zero(row.get("Stats Demo Count")),
            "projects": _int_or_zero(row.get("Stats Project Count")),
            "satisfaction": _int_or_zero(row.get("Stats Satisfaction Score")),
        }

        arch = _architecture_steps(row.get("Asset Architecture Steps"))
        colors = [c.lower().strip() for c in _split_cell_list(row.get("Asset Architecture Steps Color"))]

        doc = {
            "id": _cell_str(aid),
            "name": name,
            "family": _normalize_family(row.get("Platform Family")),
            "category": _cell_str(row.get("Platform Family Category")) or "General",
            "clouds": _clouds_from_cell(row.get("Which Cloud is it on?")),
            "maturity": _normalize_maturity(row.get("Asset Maturity")),
            "effort": _normalize_effort(row.get("Deployment Effort")),
            "demoReady": _parse_demo_ready(row.get("Is it Demo ready?")),
            "solution": _cell_str(row.get("Platform Family Solution")) or "",
            "owner": _cell_str(row.get("Asset Owner")) or _cell_str(row.get("Owner Details")),
            "ownerInit": _owner_initials(row.get("Asset Owner")),
            "desc": _cell_str(row.get("Asset Short Description")),
            "longDesc": _cell_str(row.get("Asset Long Description")),
            "architecture": arch,
            "archColors": colors,
            "quickStart": quick_start,
            "prerequisites": _parse_prerequisites(row.get("Asset Prerequisites List")),
            "dependencies": _split_cell_list(row.get("Asset Dependencies List")),
            "stats": stats,
            "changelog": [],
            "tags": _split_cell_list(row.get("Asset Tags")),
        }
        docs.append(doc)
    return docs


def dataframe_to_docs(df: pd.DataFrame) -> list[dict]:
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    df = df.loc[:, [c for c in df.columns if c and not c.lower().startswith("unnamed")]]
    df = df.dropna(axis=1, how="all")
    rows = df.to_dict(orient="records")
    out = []
    for row in rows:
        doc = {}
        for k, v in row.items():
            if k is None or str(k).strip() == "":
                continue
            doc[str(k).strip()] = cell_to_python(v)
        if any(v is not None and v != "" for v in doc.values()):
            out.append(doc)
    return out


def load_workbook(path: Path) -> dict[str, list[dict]]:
    path = path.expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Excel file not found: {path}")

    sheets = pd.read_excel(path, sheet_name=None, engine="openpyxl")
    lower_map = {str(name).strip().lower(): name for name in sheets}

    loaded: dict[str, list[dict]] = {c: [] for c in COLLECTION_SHEETS}
    for coll in COLLECTION_SHEETS:
        key = coll.lower()
        if key not in lower_map:
            continue
        raw = sheets[lower_map[key]]
        loaded[coll] = dataframe_to_docs(raw)

    if any(len(loaded[c]) > 0 for c in COLLECTION_SHEETS):
        return loaded

    for _sheet_name, raw in sheets.items():
        if looks_like_asset_template(raw):
            loaded["assets"] = dataframe_to_asset_docs(raw)
            break
    return loaded


def merge_default_collections(data: dict[str, list[dict]]) -> None:
    """If Excel omitted sheets, use DEFAULT_FAMILIES / DEFAULT_SUBMISSIONS / DEFAULT_ACTIVITY."""
    if not data["families"]:
        data["families"] = copy.deepcopy(DEFAULT_FAMILIES)
    if not data["submissions"]:
        data["submissions"] = copy.deepcopy(DEFAULT_SUBMISSIONS)
    if not data["activity"]:
        data["activity"] = copy.deepcopy(DEFAULT_ACTIVITY)


def main():
    import argparse

    p = argparse.ArgumentParser(description="Load aimplify_data.xlsx into MongoDB.")
    env_path = os.getenv("AIMPLIFY_DATA_XLSX")
    p.add_argument(
        "--file",
        type=Path,
        default=Path(env_path) if env_path else default_xlsx_path(),
        help="Path to AIMPLIFY_data.xlsx (default: backend/AIMPLIFY_data.xlsx if present)",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Parse workbook and print counts without writing to MongoDB.",
    )
    args = p.parse_args()

    try:
        data = load_workbook(args.file)
    except FileNotFoundError as e:
        print(e, file=sys.stderr)
        sys.exit(1)

    merge_default_collections(data)

    for coll in COLLECTION_SHEETS:
        print(f"{coll}: {len(data[coll])} row(s)")

    if args.dry_run:
        print("Dry run - no database writes.")
        return

    empty_all = all(len(data[c]) == 0 for c in COLLECTION_SHEETS)
    if empty_all:
        print("No data to insert (missing or empty sheets). Exiting.", file=sys.stderr)
        sys.exit(1)

    client = MongoClient(MONGODB_URI)
    db = client[MONGODB_DB]

    for coll in COLLECTION_SHEETS:
        db[coll].delete_many({})

    for coll in COLLECTION_SHEETS:
        docs = data[coll]
        if not docs:
            continue
        db[coll].insert_many(with_timestamps(docs))

    print("Load complete.")
    print(f"Database: {MONGODB_DB}")
    for coll in COLLECTION_SHEETS:
        print(f"{coll}: {db[coll].count_documents({})}")


if __name__ == "__main__":
    main()
