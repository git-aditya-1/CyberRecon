from cyberrecon.analyzers import analyze_cookies,analyze_headers,analyze_tls_fixture
def codes(items): return {x["code"] for x in items}
def test_missing_headers_are_classified(): assert {"HDR-CSP","HDR-NOSNIFF","HDR-FRAME"}<=codes(analyze_headers({"Server":"test"}))
def test_secure_headers_avoid_core_findings(): assert not analyze_headers({"Content-Security-Policy":"default-src 'self'; frame-ancestors 'none'","X-Content-Type-Options":"nosniff","Referrer-Policy":"no-referrer"})
def test_cookie_flags(): assert {"COOKIE-HTTPONLY","COOKIE-SECURE","COOKIE-SAMESITE"}==codes(analyze_cookies(["session=abc; Path=/"],True))
def test_tls_fixture_classification():
    found=analyze_tls_fixture({"protocol":"TLSv1","not_after":"2020-01-01T00:00:00Z","hostname_match":False});assert {"TLS-LEGACY","TLS-EXPIRED","TLS-HOSTNAME"}==codes(found);assert all(x["severity"]=="high" for x in found)
