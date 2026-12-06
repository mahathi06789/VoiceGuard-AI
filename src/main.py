import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from src.models import AuditRequest
from src.policy_engine import analyze_transcript
from src.risk_scorer import score_findings
from src.repository import AuditRepository

def create_app(db_path=None):
    app = FastAPI(title="VoiceGuard AI", version="1.0.0",
                  description="Deterministic voice-agent transcript safety auditor")
    repository = AuditRepository(db_path or os.getenv("VOICEGUARD_DB", "data/voiceguard.db"))

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "voiceguard-ai"}

    @app.post("/audit")
    def audit(request: AuditRequest):
        payload = request.model_dump()
        findings = analyze_transcript(request.transcript)
        risk = score_findings(findings)
        report = {
            "call_id": request.call_id,
            **risk,
            "finding_count": len(findings),
            "findings": findings,
            "compliant": len(findings) == 0,
        }
        saved, status = repository.save_once(request.call_id, payload, report)
        if status == "conflict":
            raise HTTPException(status_code=409, detail="call_id already exists with different transcript content")
        return {**saved, "processing_status": status}

    @app.get("/audit/{call_id}")
    def get_audit(call_id: str):
        report = repository.get(call_id)
        if report is None:
            raise HTTPException(status_code=404, detail="Audit record not found")
        return report

    return app

app = create_app()
