# Problem 4 – AI Voice Agent Safety & Invariant Verification

**Candidate Name:** [YOUR FULL NAME]  
**Institution & Roll Identifier:** [COLLEGE NAME | ROLL NUMBER]  
**GitHub Repository Link:** [REPOSITORY URL]  
**Target Commit Hash:** [FILL WITH EXACT COMMIT SHA BEFORE SUBMISSION]

## 1. Problem Definition
Voice agents can produce responses that expose personal information, disclose credentials, make unauthorized financial promises or violate consent requirements. At high call volumes, manual review is insufficient. The goal is to build a deterministic audit service that evaluates transcripts, identifies policy risks with supporting evidence, assigns a severity score and retains a traceable result for each call.

## 2. Solution Approach with Use Case
A reviewer or upstream voice platform submits a call ID and transcript. The service validates the input, scans agent utterances against policy rules, calculates a risk score, and persists the report. Reviewers can retrieve the result by call ID. Repeated submissions with the same ID and same content are idempotent; reuse of an ID for different content is rejected.

Trade-off: a rules-based engine was selected over model inference because it is fast, deterministic, explainable and does not require model downloads or external services. Its known limitation is reduced semantic and multilingual coverage.

## 3. User Interface
The prototype exposes a REST API and interactive Swagger UI at `/docs`. A separate frontend was intentionally excluded to prioritize correctness, reproducibility and invariant testing within the challenge time limit.

## 4. System Architecture & Technical Approach
FastAPI validates requests. The policy engine examines agent turns using bounded regular expressions and explicit policy rules. Findings include rule ID, category, severity and a short evidence excerpt. The risk scorer applies fixed weights (low=10, medium=25, high=40, critical=60), caps the total at 100, and maps it to SAFE (0), WARNING (1–39), HIGH (40–69) or CRITICAL (70–100). SQLite stores the serialized report, payload hash and unique call ID. Python standard-library hashing and SQLite transactions avoid external infrastructure.

## 5. Invariants, Concurrency & Edge Conditions
- A call ID maps to at most one stored audit record (database primary key).
- Same call ID and same normalized payload returns the existing result.
- Same call ID with different content is rejected with conflict.
- Customer turns are not scanned as agent disclosures.
- Empty/invalid transcripts are rejected by request validation.
- Risk score is always in [0,100].
- Tests cover privacy detection, financial promises, customer-turn exclusion, empty input, idempotency, conflicting IDs and score bounds.
SQLite `BEGIN IMMEDIATE` serializes competing writes for this single-instance design.

## 6. Empirical Benchmarks & Performance Metrics
No performance figures are claimed in advance. Run the service and benchmark it on the target evaluation machine using representative transcripts; record CPU, RAM, Python version, call count, concurrency, throughput and p50/p95/p99 latency here. The included tests establish functional invariants, not a production-scale 100,000-call/day capacity claim.

## 7. Trade-Off Analysis & Scalability Limits
Regex rules provide predictable latency and explainability but cannot reliably infer subtle context, sarcasm or multilingual intent. SQLite is simple and durable for a single process but becomes a write-contention and horizontal-scaling bottleneck. At 10× scale, move persistence to PostgreSQL, use a durable queue and stateless API workers, and partition analytics by time. Add policy versioning and a separately evaluated semantic classifier while retaining deterministic hard safety checks.

## 8. AI Assistance Audit Log
AI assistance used: ChatGPT (OpenAI) for implementation planning, code drafting and documentation. All generated code must be reviewed and tested by the candidate. Example of a flaw to actively verify during review: broad phone-number regular expressions can flag order IDs or other digit strings. The implementation therefore limits scanning to agent turns and uses bounded patterns; test data should be expanded to measure false positives before production use.
