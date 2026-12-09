SEVERITY_SCORE = {"informational": 0, "low": 1, "medium": 2, "high": 3}


def finding(code, title, severity, category, evidence, remediation, confirmed=False):
    if severity not in SEVERITY_SCORE:
        raise ValueError("invalid severity")
    return {
        "code": code,
        "title": title,
        "severity": severity,
        "owasp_category": category,
        "evidence": evidence,
        "remediation": remediation,
        "status": "confirmed configuration weakness" if confirmed else "potential weakness",
    }


def summarize(findings):
    counts = {level: 0 for level in SEVERITY_SCORE}
    for item in findings:
        counts[item["severity"]] += 1
    highest = max(findings, key=lambda x: SEVERITY_SCORE[x["severity"]])["severity"] if findings else "informational"
    return {"total": len(findings), "by_severity": counts, "highest_severity": highest}

