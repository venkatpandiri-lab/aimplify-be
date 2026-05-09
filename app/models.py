from datetime import datetime, timezone
from pydantic import BaseModel, Field
from typing import Literal


FamilyKey = Literal["atlas", "forge", "relay", "sentinel", "nexus"]
CloudKey = Literal["aws", "gcp", "azure"]
MaturityKey = Literal["experimental", "validated", "battle-tested"]
EffortKey = Literal["low", "medium", "high"]
SubmissionStatus = Literal["ai-review", "remediation", "governance", "approved"]
FindingStatus = Literal["pass", "warn", "fail"]


class FamilyModel(BaseModel):
    key: FamilyKey
    name: str
    tagline: str
    color: str
    bg: str
    longDesc: str
    solutions: list[str]
    useCases: list[str]
    dependsOn: list[str]
    enables: list[str]
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Prerequisite(BaseModel):
    name: str
    done: bool


class AssetStats(BaseModel):
    deployments: int
    demos: int
    projects: int
    satisfaction: int


class AssetChangeLog(BaseModel):
    ver: str
    date: str
    desc: str


class AssetModel(BaseModel):
    id: str
    name: str
    family: FamilyKey
    category: str
    clouds: list[CloudKey]
    maturity: MaturityKey
    effort: EffortKey
    demoReady: bool
    solution: str
    owner: str
    ownerInit: str
    desc: str
    longDesc: str
    architecture: list[str]
    archColors: list[str]
    quickStart: str
    prerequisites: list[Prerequisite]
    dependencies: list[str]
    stats: AssetStats
    changelog: list[AssetChangeLog]
    tags: list[str]
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class AIFinding(BaseModel):
    category: str
    status: FindingStatus
    detail: str


class SubmissionModel(BaseModel):
    id: str
    name: str
    submitter: str
    submitterInit: str
    date: str
    family: FamilyKey
    desc: str
    status: SubmissionStatus
    aiScore: int
    aiFindings: list[AIFinding]
    govReviewer: str | None = None
    govNotes: str = ""
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ActivityModel(BaseModel):
    who: str
    action: str
    what: str
    time: str
    color: str
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

