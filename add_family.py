import mongo_env  # noqa: F401 — loads backend/.env

from datetime import datetime, timezone
from pymongo import MongoClient
import os


MONGODB_URI = os.getenv("MONGODB_URI", "mongodb+srv://venkatpandiri_db_user:AmnBwgehdoZkZnL0@cluster0.drmg5bk.mongodb.net/?appName=Cluster0")
MONGODB_DB = os.getenv("MONGODB_DB", "aimplify")


families = [
    {
        "key": "Venus",
        "name": "Venus",
        "tagline": "Data & Context Platform",
        "color": "#0EA5E9",
        "bg": "#F0F9FF",
        "longDesc": "Venus is the data foundation for AI readiness and trusted enterprise context.",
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
    }
]


assets = [
    {
        "id": "STL-001",
        "name": "AI Agent Pipeline Patterns",
        "family": "Venus",
        "category": "AI DATA Retrieval",
        "clouds": ["gcp", "aws"],
        "maturity": "battle-tested",
        "effort": "medium",
        "demoReady": True,
        "solution": "Venus AI Ready Data Estate",
        "owner": "Vikram Nair",
        "ownerInit": "VN",
        "desc": "Production-grade ingestion, embedding, retrieval, and evaluation pipelines.",
        "longDesc": "Covers end-to-end RAG lifecycle with configurable ingestion and hybrid retrieval.",
        "architecture": ["Ingestion Pipeline", "Chunking & Embedding", "Hybrid Retrieval", "Eval Framework"],
        "archColors": ["blue", "purple", "orange", "green"],
        "quickStart": "git clone https://github.com/infovision/Venus-rag-patterns\npip install -r requirements.txt",
        "prerequisites": [
            {"name": "Python 3.11+", "done": True},
            {"name": "Vector DB", "done": True},
        ],
        "dependencies": ["SEN-001 Security Guardrails"],
        "stats": {"deployments": 36, "demos": 12, "projects": 8, "satisfaction": 95},
        "changelog": [{"ver": "v3.1.0", "date": "Apr 12, 2026", "desc": "Late chunking improvements"}],
        "tags": ["RAG", "Retrieval", "Embeddings"],
    }
]


submissions = [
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

activity = [
    {"who": "Manik", "action": "promoted IT Ops Agent to", "what": "Validated", "time": "2h ago", "color": "#22C55E"},
    {"who": "Abhilash", "action": "submitted", "what": "PDF Contract Analyzer", "time": "4h ago", "color": "#8B5CF6"},
    {"who": "Pratyoosh", "action": "submitted", "what": "DB Health check", "time": "4h ago", "color": "#8B5CF6"},
    {"who": "Venkat", "action": "submitted", "what": "ML Model Training", "time": "4h ago", "color": "#8B5CF6"},
]


def with_timestamps(items):
    now = datetime.now(timezone.utc)
    return [{**item, "createdAt": now, "updatedAt": now} for item in items]


def main():
    client = MongoClient(MONGODB_URI)
    db = client[MONGODB_DB]

    # db.families.delete_many({})
    # db.assets.delete_many({})
    # db.submissions.delete_many({})
    # db.activity.delete_many({})

    db.families.insert_many(with_timestamps(families))
    db.assets.insert_many(with_timestamps(assets))
    db.submissions.insert_many(with_timestamps(submissions))
    db.activity.insert_many(with_timestamps(activity))

    print("Seed complete.")
    print(f"Database: {MONGODB_DB}")
    print(f"Families: {db.families.count_documents({})}")
    print(f"Assets: {db.assets.count_documents({})}")
    print(f"Submissions: {db.submissions.count_documents({})}")
    print(f"Activity: {db.activity.count_documents({})}")


if __name__ == "__main__":
    main()

