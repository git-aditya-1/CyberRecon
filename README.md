# CyberRecon

CyberRecon is an independently implemented defensive web-application security assessment framework for controlled loopback laboratories. It combines a Flask REST API, React dashboard, SQLite history, rule-based OWASP-aligned findings, bounded optional Nmap integration, and HTML/JSON reporting.

> Authorized educational use only. Live requests and scans are technically restricted to `localhost`, `127.0.0.1`, and `::1`.

## Features

- HTTP header, CSP, HSTS, clickjacking, cookie, and controlled TLS-fixture analysis
- Optional Nmap discovery using safe argument arrays, with a graceful unavailable state
- Synthetic, clearly labeled subdomain and historical-URL demonstrations
- Evidence, severity, OWASP mapping, remediation, and careful weakness wording
- Responsive dark React dashboard with progress, history, charts, findings, and report downloads
- SQLite persistence and downloadable JSON/HTML reports
- Controlled Flask lab with intentionally weak and hardened routes

The three-tier configuration/orchestration/results concept is inspired by the supplied academic reconnaissance reference. All code, safeguards, UI, fixtures, results, and documentation here are independently produced; no identities, screenshots, declarations, or experimental results were reused.

## Windows quick start

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
$env:PYTHONPATH = "backend"
.venv\Scripts\python backend\run.py
```

In a second terminal, start the optional live lab:

```powershell
$env:PYTHONPATH = "backend"
.venv\Scripts\python demo\lab_app.py
```

In a third terminal:

```powershell
Set-Location frontend
cmd /c npm install
cmd /c npm run dev
```

Open `http://127.0.0.1:5173`. The default fixture requires no running lab. Choose **Live loopback service** to inspect the lab on port 5055.

## Verification

```powershell
$env:PYTHONPATH = "backend"
python -m pytest -q
Push-Location frontend
cmd /c npm test -- --run
cmd /c npm run build
Pop-Location
```

See `docs/SECURITY_MODEL.md` before extending scope. Nmap is optional; install it separately and put `nmap.exe` on `PATH` to enable live local discovery.

## Structure

```text
backend/cyberrecon/  Flask API and assessment engine
demo/                Controlled loopback lab
frontend/            React/Vite dashboard
tests/               Pytest security and behavior tests
docs/                Architecture, API, security, test and interview guides
```

Copyright Aditya Kumar. Licensed under the repository's MIT license.
