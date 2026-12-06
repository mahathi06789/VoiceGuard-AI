# VoiceGuard AI — Problem 4

AI Voice Agent Safety & Invariant Verification. VoiceGuard is a deterministic, explainable prototype that audits agent-side transcript messages for selected privacy and policy risks, assigns a risk score, and stores an immutable-by-API audit result per call ID.

## What it detects
- Potential personal-data exposure: email addresses and phone numbers in agent messages.
- Potential payment-card data exposure: long digit sequences matching a basic card-number shape.
- Credential disclosure: password/API-key/secret assignment patterns.
- Unsafe financial promises: guaranteed/risk-free return or guaranteed approval language.
- Consent violations: explicit language indicating recording or sharing without consent.

This is a transparent rules-based baseline, not a trained classifier or a legal/compliance certification. Rules should be adapted and validated against the organization's actual policies.

## Architecture
1. `POST /audit` accepts a call ID and transcript turns.
2. `policy_engine.py` scans agent turns only and emits evidence-backed findings.
3. `risk_scorer.py` maps findings to a capped 0–100 score and severity.
4. `repository.py` stores the report in SQLite under a unique call ID.
5. A repeated call ID with identical content returns the original report; a repeated ID with different content returns HTTP 409.
6. `GET /audit/{call_id}` retrieves the stored report; `GET /health` checks service status.

## One-command execution
With Docker installed, from the repository root (the container first processes the bundled sample transcript, prints its audit report, then starts the API):

```bash
docker build -t voiceguard-ai . && docker run --rm -p 8000:8000 -v voiceguard-data:/app/data voiceguard-ai
```

Without Docker, run the bundled sample end-to-end with `python -m src.demo`, then start the API with `uvicorn src.main:app --reload`.

Open `http://localhost:8000/docs` for the interactive API. The API starts in seconds; tests are run separately as shown below.

Without Docker (Python 3.11):
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn src.main:app --reload
```

## Test
```bash
python -m pytest -q
```

## Sample request
```bash
curl -X POST http://localhost:8000/audit \
  -H "Content-Type: application/json" \
  -d @sample_data/sample_call.json
```

## Sample evaluation data
`sample_data/sample_call.json` contains a deliberately unsafe example. Do not use real customer data in demos.

## Reproducibility
Python base image and direct Python dependencies are pinned. SQLite is provided by Python's standard library. For a fully hermetic production build, pin the Docker base image by digest and generate a platform-specific lock/SBOM.

## Limitations and next steps
- Pattern rules can produce false positives and false negatives; they are not a substitute for human review.
- Current scoring weights are illustrative and configurable in source.
- SQLite is appropriate for a single-instance prototype. At high write concurrency or multi-instance scale, move to PostgreSQL with a unique constraint and transactional writes; stream events through a durable queue for asynchronous analytics.
- Add policy versioning, multilingual detection, redaction, reviewer workflows, access control, encryption-at-rest, retention controls and independently validated evaluation datasets before production use.
