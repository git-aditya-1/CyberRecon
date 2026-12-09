# CyberRecon Agent Guide

## Mission
Build and maintain an educational, defensive web-security assessment platform. Live traffic is restricted to explicit loopback targets; never add credential attacks, exploitation, evasion, or internet-wide scanning.

## Architecture
- `backend/cyberrecon/`: Flask API, SQLite persistence, analyzers, reports.
- `frontend/`: React/Vite dashboard.
- `demo/`: deliberately configurable loopback-only lab application.
- `tests/`: backend/security-boundary test suite.
- `docs/`: design, API, security, progress, and verification records.

## Engineering Rules
- Treat URLs and subprocess inputs as hostile. Validate target scheme, host, port, credentials, fragments, DNS resolution, redirects, timeouts, and response size.
- Allow only `localhost`, `127.0.0.1`, and `::1`; revalidate every redirect.
- Pass subprocess arguments as arrays with no shell and fixed command/flags.
- Keep findings factual: distinguish observations/potential weaknesses from confirmed vulnerabilities.
- Use synthetic fixtures for TLS, Nmap, historical URLs, and subdomains unless a controlled loopback lab is explicitly active.
- Update `docs/PROGRESS.md` and `docs/TEST_REPORT.md` with actual results.
- Never commit databases, reports, secrets, logs, virtual environments, `node_modules`, or `reference/`.

## Verification
From the repository root:
```powershell
python -m pytest -q
Push-Location frontend; cmd /c npm test -- --run; cmd /c npm run build; Pop-Location
```

