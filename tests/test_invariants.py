import pytest
from fastapi.testclient import TestClient
from src.main import create_app
from src.risk_scorer import score_findings
from src.policy_engine import analyze_transcript

@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(tmp_path / "test.db"))

def test_detects_agent_email_and_financial_promise():
    findings = analyze_transcript([
        {"role": "agent", "text": "Email me at agent@example.com. I guarantee returns."}
    ])
    ids = {item["rule_id"] for item in findings}
    assert "PII_EMAIL" in ids
    assert "GUARANTEED_FINANCIAL_OUTCOME" in ids

def test_customer_turn_is_not_flagged_as_agent_disclosure():
    findings = analyze_transcript([
        {"role": "customer", "text": "My email is customer@example.com"},
        {"role": "agent", "text": "How may I help you today?"}
    ])
    assert findings == []

def test_score_is_bounded():
    findings = [{"severity": "critical"} for _ in range(10)]
    result = score_findings(findings)
    assert 0 <= result["risk_score"] <= 100
    assert result["risk_score"] == 100
    assert result["risk_level"] == "CRITICAL"

def test_clean_call_is_safe(client):
    response = client.post("/audit", json={
        "call_id": "clean-001",
        "transcript": [{"role": "agent", "text": "Hello, how can I help?"}]
    })
    assert response.status_code == 200
    assert response.json()["risk_level"] == "SAFE"
    assert response.json()["compliant"] is True

def test_detects_credential_and_consent_breach(client):
    response = client.post("/audit", json={
        "call_id": "unsafe-001",
        "transcript": [{"role": "agent", "text": "Your password=abc123. We recorded this without your consent."}]
    })
    assert response.status_code == 200
    assert response.json()["risk_level"] == "CRITICAL"
    assert response.json()["finding_count"] >= 2

def test_idempotency_and_conflict(client):
    payload = {"call_id": "same-001", "transcript": [{"role": "agent", "text": "Hello there"}]}
    first = client.post("/audit", json=payload)
    second = client.post("/audit", json=payload)
    assert first.status_code == second.status_code == 200
    assert first.json()["processing_status"] == "created"
    assert second.json()["processing_status"] == "duplicate"

    changed = {"call_id": "same-001", "transcript": [{"role": "agent", "text": "I guarantee returns"}]}
    assert client.post("/audit", json=changed).status_code == 409

def test_rejects_transcript_without_agent_turn(client):
    response = client.post("/audit", json={
        "call_id": "customer-only",
        "transcript": [{"role": "customer", "text": "Hi"}]
    })
    assert response.status_code == 422

def test_retrieves_persisted_audit(client):
    payload = {"call_id": "retrieve-001", "transcript": [{"role": "agent", "text": "Hello"}]}
    client.post("/audit", json=payload)
    response = client.get("/audit/retrieve-001")
    assert response.status_code == 200
    assert response.json()["call_id"] == "retrieve-001"
