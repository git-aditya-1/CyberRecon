# Interview Guide

## What problem does CyberRecon solve?

It gives developers a reproducible, safe way to inspect common web security configuration mistakes, retain evidence, classify risk, and produce reviewable reports without permitting internet targets.

## Why Flask and React?

Flask keeps the security orchestration and REST surface explicit and testable. React separates the interactive dashboard from assessment policy. Vite provides a small build system and development proxy.

## Why SQLite?

SQLite supplies transactional persistence with no service dependency, ideal for a local portfolio application. Parameterized queries prevent SQL injection and foreign keys preserve relationships.

## How is SSRF prevented?

The API parses the URL, restricts its scheme/hostname/port, resolves the name, verifies every address is loopback, forbids credentials/fragments, and repeats validation at each redirect. Time, size, and redirect bounds constrain local-service abuse.

## How is command injection prevented?

Nmap receives a fixed argument array through `subprocess.run` with `shell=False`. Only a validated hostname and parsed integer port can occupy variable positions. Users cannot submit flags.

## What do Nmap results mean?

Nmap performs TCP connection and service-version detection for the one authorized port. An open service is exposure evidence, not automatically a vulnerability. XML is parsed into structured service records.

## What is CSP?

Content Security Policy constrains where browser content can load from and where a page may be framed. Missing or wildcard-heavy policies raise configuration findings; CSP reduces impact but does not fix unsafe application code.

## Why check cookie flags?

`HttpOnly` limits script access, `Secure` limits HTTPS cookies to encrypted transport, and `SameSite` reduces cross-site request contexts. Correct values depend on application flows.

## What are HSTS and TLS?

TLS encrypts and authenticates transport. HSTS tells browsers to use HTTPS for a duration. CyberRecon flags legacy protocols, expiry/hostname mismatch in fixtures, absent HSTS on HTTPS, and weak HSTS duration.

## How are OWASP categories used?

Rules map configuration and cryptographic observations primarily to OWASP Top 10 A05:2021 Security Misconfiguration and A02:2021 Cryptographic Failures. Mapping is explanatory, not a claim of full OWASP coverage.

## How does risk classification work?

Each deterministic rule supplies severity, evidence, category, remediation, and epistemic status. The summary counts severities and selects the highest. High is reserved for concrete legacy/expired/mismatched TLS fixture evidence.

## How would you scale it?

Move assessments to a local worker queue, normalize finding tables further, stream progress events, add certificate-chain collection, introduce migration tooling, and isolate collectors in a sandbox while retaining the same scope gate.
