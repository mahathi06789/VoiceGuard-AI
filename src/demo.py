"""Run the bundled sample transcript through the same core audit pipeline."""
import json
from pathlib import Path
from src.policy_engine import analyze_transcript
from src.risk_scorer import score_findings
from src.repository import AuditRepository


def main():
    sample_path = Path(__file__).resolve().parents[1] / "sample_data" / "sample_call.json"
    payload = json.loads(sample_path.read_text(encoding="utf-8"))
    findings = analyze_transcript(payload["transcript"])
    report = {
        "call_id": payload["call_id"],
        **score_findings(findings),
        "finding_count": len(findings),
        "findings": findings,
        "compliant": len(findings) == 0,
    }
    repo = AuditRepository("data/demo.db")
    saved, status = repo.save_once(payload["call_id"], payload, report)
    print(json.dumps({**saved, "processing_status": status}, indent=2))


if __name__ == "__main__":
    main()
