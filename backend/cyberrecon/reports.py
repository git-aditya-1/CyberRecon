import html
import json
from pathlib import Path


def generate_reports(assessment, output_dir):
    root = Path(output_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    assessment_id = int(assessment["id"])
    json_path = (root / f"assessment-{assessment_id}.json").resolve()
    html_path = (root / f"assessment-{assessment_id}.html").resolve()
    if root not in json_path.parents or root not in html_path.parents:
        raise ValueError("invalid report path")
    json_path.write_text(json.dumps(assessment, indent=2), encoding="utf-8")
    finding_rows = "".join(
        f"<tr><td>{html.escape(f['severity'])}</td><td>{html.escape(f['title'])}</td><td>{html.escape(f['owasp_category'])}</td><td>{html.escape(f['evidence'])}</td><td>{html.escape(f['remediation'])}</td></tr>"
        for f in assessment.get("findings", [])
    )
    document = f"""<!doctype html><html lang='en'><head><meta charset='utf-8'><title>CyberRecon Assessment {assessment_id}</title><style>body{{font:15px system-ui;max-width:1100px;margin:40px auto;color:#172033}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #ccd5e1;padding:9px;text-align:left;vertical-align:top}}th{{background:#edf2f7}}code{{background:#edf2f7;padding:2px 5px}}</style></head><body><h1>CyberRecon Assessment Report</h1><p><strong>Target:</strong> <code>{html.escape(assessment['target'])}</code></p><p><strong>Status:</strong> {html.escape(assessment['status'])}</p><h2>Summary</h2><pre>{html.escape(json.dumps(assessment.get('summary'), indent=2))}</pre><h2>Findings</h2><table><thead><tr><th>Severity</th><th>Finding</th><th>OWASP</th><th>Evidence</th><th>Remediation</th></tr></thead><tbody>{finding_rows}</tbody></table><h2>Scope and limitations</h2><p>This defensive assessment is restricted to an allowlisted loopback laboratory target. Results are configuration observations, not proof of exploitability. Synthetic reconnaissance is clearly labeled and does not represent live DNS or archive data.</p></body></html>"""
    html_path.write_text(document, encoding="utf-8")
    return {"json": str(json_path), "html": str(html_path)}

