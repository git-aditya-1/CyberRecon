from pathlib import Path

from flask import Flask, jsonify, request, send_file

from .analyzers import analyze_cookies, analyze_headers, analyze_hsts, analyze_tls_fixture
from .config import Config
from .db import Database
from .fetcher import FetchError, safe_fetch
from .network import run_nmap, synthetic_recon
from .reports import generate_reports
from .risk import summarize
from .validation import TargetValidationError, validate_target


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    db = Database(app.config["DATABASE"])
    db.initialize()
    app.extensions["cyberrecon_db"] = db

    @app.after_request
    def api_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'")
        return response

    @app.errorhandler(TargetValidationError)
    def invalid_target(exc): return jsonify(error={"code": "invalid_target", "message": str(exc)}), 400

    @app.errorhandler(404)
    def not_found(_): return jsonify(error={"code": "not_found", "message": "resource not found"}), 404

    @app.errorhandler(413)
    def too_large(_): return jsonify(error={"code": "payload_too_large", "message": "request payload is too large"}), 413

    @app.get("/api/health")
    def health(): return jsonify(status="ok", service="cyberrecon")

    @app.get("/api/assessments")
    def history(): return jsonify(assessments=db.list_assessments())

    @app.get("/api/assessments/<int:assessment_id>")
    def detail(assessment_id):
        item = db.get_assessment(assessment_id)
        return jsonify(item) if item else (jsonify(error={"code": "not_found", "message": "assessment not found"}), 404)

    @app.post("/api/assessments")
    def assess():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify(error={"code": "invalid_request", "message": "JSON object required"}), 400
        target = validate_target(payload.get("target"))
        live = payload.get("mode", "fixture") == "live"
        if payload.get("mode", "fixture") not in {"live", "fixture"}:
            return jsonify(error={"code": "invalid_request", "message": "mode must be live or fixture"}), 400
        config = {"mode": "live" if live else "controlled fixture", "network_scan": bool(payload.get("network_scan", False))}
        assessment_id = db.create_assessment(target.url, config)
        try:
            if live:
                response = safe_fetch(target.url, app.config["FETCH_TIMEOUT"], app.config["MAX_RESPONSE_BYTES"])
                headers, cookies, final_url, status = response["headers"], response["set_cookies"], response["url"], response["status"]
                tls_fixture = None
            else:
                fixture = payload.get("fixture") if isinstance(payload.get("fixture"), dict) else {}
                headers = fixture.get("headers", {"Server": "CyberRecon-Lab"})
                cookies = fixture.get("cookies", ["session=demo; Path=/"])
                tls_fixture = fixture.get("tls", {"protocol": "TLSv1.2", "not_after": "2035-01-01T00:00:00Z", "hostname_match": True})
                final_url, status = target.url, 200
            is_https = final_url.startswith("https://")
            findings = analyze_headers(headers) + analyze_hsts(headers, is_https) + analyze_cookies(cookies, is_https)
            if tls_fixture:
                findings += analyze_tls_fixture(tls_fixture)
            network = run_nmap(target.hostname, target.port, app.config["NMAP_TIMEOUT"]) if config["network_scan"] else {"available": False, "services": [], "message": "Network scan not requested."}
            result_summary = summarize(findings)
            result_summary.update({"http_status": status, "network": network, "recon": synthetic_recon(target.hostname)})
            db.complete_assessment(assessment_id, findings, result_summary)
            item = db.get_assessment(assessment_id)
            paths = generate_reports(item, app.config["REPORT_DIR"])
            for format_name, path in paths.items(): db.add_report(assessment_id, format_name, path)
            return jsonify(db.get_assessment(assessment_id)), 201
        except (FetchError, OSError, ValueError) as exc:
            db.fail_assessment(assessment_id)
            return jsonify(error={"code": "assessment_failed", "message": str(exc)}, assessment_id=assessment_id), 422

    @app.get("/api/assessments/<int:assessment_id>/reports/<format_name>")
    def report(assessment_id, format_name):
        if format_name not in {"json", "html"}:
            return jsonify(error={"code": "invalid_format", "message": "format must be json or html"}), 400
        item = db.get_assessment(assessment_id)
        if not item: return jsonify(error={"code": "not_found", "message": "assessment not found"}), 404
        expected = Path(app.config["REPORT_DIR"]).resolve() / f"assessment-{assessment_id}.{format_name}"
        if not expected.is_file(): return jsonify(error={"code": "not_found", "message": "report not found"}), 404
        return send_file(expected, as_attachment=True, download_name=expected.name)

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)

