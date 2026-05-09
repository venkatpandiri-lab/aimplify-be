const mongoose = require("mongoose");

const FamilySchema = new mongoose.Schema(
  {
    key: { type: String, required: true, unique: true, enum: ["atlas", "forge", "relay", "sentinel", "nexus"] },
    name: { type: String, required: true },
    tagline: { type: String, required: true },
    color: { type: String, required: true },
    bg: { type: String, required: true },
    longDesc: { type: String, required: true },
    solutions: [{ type: String, required: true }],
    useCases: [{ type: String, required: true }],
    dependsOn: [{ type: String, required: true }],
    enables: [{ type: String, required: true }],
  },
  { timestamps: true, collection: "families" }
);

const AssetSchema = new mongoose.Schema(
  {
    id: { type: String, required: true, unique: true },
    name: { type: String, required: true },
    family: { type: String, required: true, index: true },
    category: { type: String, required: true },
    clouds: [{ type: String, enum: ["aws", "gcp", "azure"], required: true }],
    maturity: { type: String, enum: ["experimental", "validated", "battle-tested"], required: true, index: true },
    effort: { type: String, enum: ["low", "medium", "high"], required: true },
    demoReady: { type: Boolean, required: true, index: true },
    solution: { type: String, required: true },
    owner: { type: String, required: true },
    ownerInit: { type: String, required: true },
    desc: { type: String, required: true },
    longDesc: { type: String, required: true },
    architecture: [{ type: String, required: true }],
    archColors: [{ type: String, required: true }],
    quickStart: { type: String, required: true },
    prerequisites: [{ name: String, done: Boolean }],
    dependencies: [{ type: String }],
    stats: {
      deployments: Number,
      demos: Number,
      projects: Number,
      satisfaction: Number,
    },
    changelog: [{ ver: String, date: String, desc: String }],
    tags: [{ type: String }],
  },
  { timestamps: true, collection: "assets" }
);

const SubmissionSchema = new mongoose.Schema(
  {
    id: { type: String, required: true, unique: true },
    name: { type: String, required: true },
    submitter: { type: String, required: true },
    submitterInit: { type: String, required: true },
    date: { type: String, required: true },
    family: { type: String, required: true, index: true },
    desc: { type: String, required: true },
    status: { type: String, enum: ["ai-review", "remediation", "governance", "approved"], required: true, index: true },
    aiScore: { type: Number, required: true },
    aiFindings: [{ category: String, status: String, detail: String }],
    govReviewer: { type: String, default: null },
    govNotes: { type: String, default: "" },
  },
  { timestamps: true, collection: "submissions" }
);

const ActivitySchema = new mongoose.Schema(
  {
    who: String,
    action: String,
    what: String,
    time: String,
    color: String,
  },
  { timestamps: true, collection: "activity" }
);

module.exports = {
  FamilyModel: mongoose.model("Family", FamilySchema),
  AssetModel: mongoose.model("Asset", AssetSchema),
  SubmissionModel: mongoose.model("Submission", SubmissionSchema),
  ActivityModel: mongoose.model("Activity", ActivitySchema),
};

