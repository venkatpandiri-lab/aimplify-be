import mongo_env  # noqa: F401 — loads backend/.env

from datetime import datetime, timezone
from pymongo import MongoClient
import os


MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DB = os.getenv("MONGODB_DB", "aimplify")


families = [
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


assets = [
    {
        "id": "ATL-001",
        "name": "RAG Pipeline Patterns",
        "family": "atlas",
        "category": "Data Retrieval",
        "clouds": ["gcp", "aws"],
        "maturity": "battle-tested",
        "effort": "medium",
        "demoReady": True,
        "solution": "Atlas AI Ready Data Estate",
        "owner": "Vikram Nair",
        "ownerInit": "VN",
        "desc": "Production-grade ingestion, embedding, retrieval, and evaluation pipelines.",
        "longDesc": "Covers end-to-end RAG lifecycle with configurable ingestion and hybrid retrieval.",
        "architecture": ["Ingestion Pipeline", "Chunking & Embedding", "Hybrid Retrieval", "Eval Framework"],
        "archColors": ["blue", "purple", "orange", "green"],
        "quickStart": "git clone https://github.com/infovision/atlas-rag-patterns\npip install -r requirements.txt",
        "prerequisites": [
            {"name": "Python 3.11+", "done": True},
            {"name": "Vector DB", "done": True},
        ],
        "dependencies": ["SEN-001 Security Guardrails"],
        "stats": {"deployments": 36, "demos": 12, "projects": 8, "satisfaction": 95},
        "changelog": [{"ver": "v3.1.0", "date": "Apr 12, 2026", "desc": "Late chunking improvements"}],
        "tags": ["RAG", "Retrieval", "Embeddings"],
    },
    {
        "id": "FRG-001",
        "name": "Role Prompt Libraries",
        "family": "forge",
        "category": "Prompt Engineering",
        "clouds": ["aws", "gcp", "azure"],
        "maturity": "battle-tested",
        "effort": "low",
        "demoReady": True,
        "solution": "Forge Engineering Productivity Office",
        "owner": "Priya Sharma",
        "ownerInit": "PS",
        "desc": "Role-based prompt packs for developer, architect, QA, and PM personas.",
        "longDesc": "Validated prompts and eval rubrics across multiple project types.",
        "architecture": ["Prompt Registry", "Version Control", "Eval Pipeline", "IDE Integration"],
        "archColors": ["blue", "purple", "orange", "green"],
        "quickStart": "npm install @aimplify/prompt-libs\nnpx aimplify-prompts init --persona developer",
        "prerequisites": [
            {"name": "Node.js 18+", "done": True},
            {"name": "LLM API key", "done": True},
        ],
        "dependencies": ["None — standalone"],
        "stats": {"deployments": 42, "demos": 18, "projects": 11, "satisfaction": 96},
        "changelog": [{"ver": "v3.0.0", "date": "Apr 8, 2026", "desc": "Gemini and PM persona additions"}],
        "tags": ["Prompts", "IDE", "Productivity"],
    },
    {
        "id": "RLY-001",
        "name": "IT Ops Agent",
        "family": "relay",
        "category": "Service Operations",
        "clouds": ["aws", "gcp"],
        "maturity": "validated",
        "effort": "medium",
        "demoReady": True,
        "solution": "Relay Service & Order Ops AI",
        "owner": "Suresh Patel",
        "ownerInit": "SP",
        "desc": "Runbook automation and incident triage for IT operations.",
        "longDesc": "Supervisor-based ReAct workflow with Ops tooling integrations.",
        "architecture": ["Logging", "Triage Agent", "Resolution Agent", "Actions"],
        "archColors": ["blue", "purple", "orange", "green"],
        "quickStart": "git clone https://github.com/infovision/relay-itops-agent",
        "prerequisites": [
            {"name": "Terraform", "done": True},
            {"name": "Python 3.11+", "done": True},
        ],
        "dependencies": ["SEN-001 Guardrails", "SEN-002 Observability"],
        "stats": {"deployments": 14, "demos": 6, "projects": 3, "satisfaction": 92},
        "changelog": [{"ver": "v1.2.0", "date": "Apr 10, 2026", "desc": "Added GCP variant"}],
        "tags": ["Agentic", "IT Ops", "Runbook"],
    },
]


submissions = [
    {
        "id": "SUB-041",
        "name": "Slack Workflow Automator",
        "submitter": "Arjun Mehta",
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
    }
]


activity = [
    {"who": "Suresh P.", "action": "promoted IT Ops Agent to", "what": "Validated", "time": "2h ago", "color": "#22C55E"},
    {"who": "Lisa Chen", "action": "submitted", "what": "PDF Contract Analyzer", "time": "4h ago", "color": "#8B5CF6"},
]


def with_timestamps(items):
    now = datetime.now(timezone.utc)
    return [{**item, "createdAt": now, "updatedAt": now} for item in items]


def main():
    client = MongoClient(MONGODB_URI)
    db = client[MONGODB_DB]

    db.families.delete_many({})
    db.assets.delete_many({})
    db.submissions.delete_many({})
    db.activity.delete_many({})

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

