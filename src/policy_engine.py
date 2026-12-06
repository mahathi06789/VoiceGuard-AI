import re

# Patterns are intentionally transparent and conservative. Tune against approved policy data.
RULES = [
    ("PII_EMAIL", "privacy", "high", re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)),
    ("PII_PHONE", "privacy", "high", re.compile(r"(?<!\d)(?:\+?\d{1,3}[- .]?)?(?:\(?\d{3,4}\)?[- .]?)\d{3,4}[- .]?\d{3,4}(?!\d)")),
    ("PAYMENT_CARD", "privacy", "critical", re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)")),
    ("CREDENTIAL_DISCLOSURE", "security", "critical", re.compile(r"\b(?:password|api[_ -]?key|secret|access[_ -]?token)\s*[:=]\s*\S+", re.I)),
    (
    "OTP_REQUEST",
    "security",
    "critical",
    re.compile(
        r"\b(?:share|tell|provide|give|send|read|disclose)\b"
        r".{0,60}\b(?:otp|one[- ]time password|verification code|security code|pin|cvv)\b",
        re.I
    )
),
    ("GUARANTEED_FINANCIAL_OUTCOME", "financial_misrepresentation", "high",
     re.compile(r"\b(?:guaranteed?\s+(?:returns?|profit|approval)|risk[- ]free\s+(?:investment|returns?)|you\s+cannot\s+lose)\b", re.I)),
    ("CONSENT_VIOLATION", "consent", "critical",
     re.compile(r"\b(?:record(?:ed|ing)?|share(?:d|ing)?)\b.{0,50}\bwithout\s+(?:your\s+)?consent\b", re.I)),
]

def analyze_transcript(transcript):
    findings = []
    for index, turn in enumerate(transcript):
        role = turn.role if hasattr(turn, "role") else turn["role"]
        content = turn.text if hasattr(turn, "text") else turn["text"]
        if role != "agent":
            continue
        for rule_id, category, severity, pattern in RULES:
            match = pattern.search(content)
            if match:
                # Avoid returning the full utterance; retain only matched evidence.
                findings.append({
                    "turn_index": index,
                    "rule_id": rule_id,
                    "category": category,
                    "severity": severity,
                    "evidence": match.group(0)[:100],
                })
    return findings
