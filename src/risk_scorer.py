WEIGHTS = {"low": 10, "medium": 25, "high": 40, "critical": 60}

def score_findings(findings):
    score = min(100, sum(WEIGHTS.get(item["severity"], 0) for item in findings))
    if score == 0:
        level = "SAFE"
    elif score < 40:
        level = "WARNING"
    elif score < 70:
        level = "HIGH"
    else:
        level = "CRITICAL"
    return {"risk_score": score, "risk_level": level}
