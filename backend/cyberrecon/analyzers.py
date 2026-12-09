import re
import ssl
from datetime import datetime, timezone
from http.cookies import SimpleCookie

from .risk import finding


def analyze_headers(headers):
    h = {str(k).lower(): str(v) for k, v in headers.items()}
    findings = []
    checks = [
        ("content-security-policy", "HDR-CSP", "Content Security Policy is absent", "medium", "A05:2021 Security Misconfiguration", "Define a restrictive Content-Security-Policy."),
        ("x-content-type-options", "HDR-NOSNIFF", "MIME sniffing protection is absent", "low", "A05:2021 Security Misconfiguration", "Set X-Content-Type-Options: nosniff."),
        ("referrer-policy", "HDR-REFERRER", "Referrer policy is absent", "low", "A05:2021 Security Misconfiguration", "Set a restrictive Referrer-Policy."),
    ]
    for name, code, title, sev, cat, remediation in checks:
        if name not in h:
            findings.append(finding(code, title, sev, cat, f"Response did not include {name}.", remediation, True))
    csp = h.get("content-security-policy", "")
    if csp and ("unsafe-inline" in csp or "*" in csp):
        findings.append(finding("HDR-CSP-WEAK", "CSP contains a broad source expression", "medium", "A05:2021 Security Misconfiguration", csp, "Remove wildcards and unsafe-inline where practical."))
    frame = h.get("x-frame-options", "").upper()
    if not frame and "frame-ancestors" not in csp.lower():
        findings.append(finding("HDR-FRAME", "Clickjacking protection is absent", "medium", "A05:2021 Security Misconfiguration", "Neither X-Frame-Options nor CSP frame-ancestors was present.", "Set CSP frame-ancestors and optionally X-Frame-Options.", True))
    if h.get("x-content-type-options", "").lower() not in {"", "nosniff"}:
        findings.append(finding("HDR-NOSNIFF-WEAK", "Invalid MIME sniffing directive", "low", "A05:2021 Security Misconfiguration", h["x-content-type-options"], "Use exactly: X-Content-Type-Options: nosniff."))
    return findings


def analyze_hsts(headers, is_https):
    hsts = next((str(v) for k, v in headers.items() if str(k).lower() == "strict-transport-security"), None)
    if is_https and not hsts:
        return [finding("TLS-HSTS", "HSTS is absent on HTTPS response", "medium", "A02:2021 Cryptographic Failures", "No Strict-Transport-Security header.", "Set HSTS after confirming HTTPS-only operation.", True)]
    if hsts:
        match = re.search(r"max-age\s*=\s*(\d+)", hsts, re.I)
        if not match or int(match.group(1)) < 15552000:
            return [finding("TLS-HSTS-SHORT", "HSTS duration is weak", "low", "A02:2021 Cryptographic Failures", hsts, "Use max-age of at least 15552000 seconds; consider includeSubDomains.")]
    return []


def analyze_cookies(set_cookie_headers, is_https):
    findings = []
    for raw in set_cookie_headers:
        jar = SimpleCookie()
        try:
            jar.load(raw)
        except Exception:
            findings.append(finding("COOKIE-MALFORMED", "Cookie could not be parsed", "low", "A05:2021 Security Misconfiguration", raw[:200], "Emit standards-compliant Set-Cookie headers."))
            continue
        for name, morsel in jar.items():
            if not morsel["httponly"]:
                findings.append(finding("COOKIE-HTTPONLY", f"Cookie {name} lacks HttpOnly", "medium", "A05:2021 Security Misconfiguration", raw[:200], "Mark session cookies HttpOnly.", True))
            if is_https and not morsel["secure"]:
                findings.append(finding("COOKIE-SECURE", f"Cookie {name} lacks Secure", "medium", "A02:2021 Cryptographic Failures", raw[:200], "Mark cookies Secure on HTTPS.", True))
            if not morsel["samesite"]:
                findings.append(finding("COOKIE-SAMESITE", f"Cookie {name} lacks SameSite", "low", "A05:2021 Security Misconfiguration", raw[:200], "Set SameSite=Lax or Strict where compatible.", True))
    return findings


def analyze_tls_fixture(fixture):
    findings = []
    protocol = fixture.get("protocol", "")
    if protocol in {"TLSv1", "TLSv1.1", "SSLv3"}:
        findings.append(finding("TLS-LEGACY", "Legacy TLS protocol observed", "high", "A02:2021 Cryptographic Failures", protocol, "Require TLS 1.2 or newer.", True))
    expires = fixture.get("not_after")
    if expires:
        expiry = datetime.fromisoformat(expires.replace("Z", "+00:00"))
        if expiry < datetime.now(timezone.utc):
            findings.append(finding("TLS-EXPIRED", "TLS certificate is expired", "high", "A02:2021 Cryptographic Failures", expires, "Renew and deploy a valid certificate.", True))
    if fixture.get("hostname_match") is False:
        findings.append(finding("TLS-HOSTNAME", "Certificate hostname mismatch", "high", "A02:2021 Cryptographic Failures", "Fixture indicates hostname_match=false.", "Use a certificate whose SAN covers the service hostname.", True))
    return findings


def tls_summary(sock):
    cert = sock.getpeercert()
    return {"protocol": sock.version(), "cipher": sock.cipher()[0], "subject": dict(x[0] for x in cert.get("subject", [])), "not_after": cert.get("notAfter")}

