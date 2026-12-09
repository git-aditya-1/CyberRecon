<div align="center">
  <img src="docs/assets/cyberrecon.svg" width="96" height="96" alt="CyberRecon shield logo">
  <h1>CyberRecon</h1>
  <p><strong>Automated Web Application Security Assessment Framework</strong></p>
  <p>Inspect security configurations in a local lab, review the evidence, and export actionable findings.</p>
  <p>
    <img src="https://img.shields.io/badge/Python-backend-3776AB?logo=python&amp;logoColor=white" alt="Python">
    <img src="https://img.shields.io/badge/Flask-REST%20API-222222?logo=flask" alt="Flask">
    <img src="https://img.shields.io/badge/React-dashboard-149ECA?logo=react&amp;logoColor=white" alt="React">
    <img src="https://img.shields.io/badge/Nmap-optional-345D79" alt="Nmap optional">
    <img src="https://img.shields.io/badge/SQLite-local%20storage-003B57?logo=sqlite" alt="SQLite">
    <img src="https://img.shields.io/badge/pytest-backend%20tests-0A9EDC?logo=pytest&amp;logoColor=white" alt="pytest">
    <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-238636" alt="MIT license"></a>
  </p>
  <p><a href="#quick-start">Quick start</a> · <a href="#dashboard">Dashboard</a> · <a href="#architecture">Architecture</a> · <a href="#security-model">Security model</a> · <a href="#verification">Verification</a></p>
</div>

## Overview

Checking response headers, cookie attributes, and transport settings by hand takes time. It also makes it easy to record inconsistent evidence across runs. CyberRecon applies the same configuration rules to each assessment, saves the findings in SQLite, and produces HTML and JSON reports with remediation guidance.

The project is designed for developers validating local configurations, students learning web security, and reviewers exploring a small defensive security tool. It observes configuration and assigns rule-based severity. A finding can confirm that a header is absent, while exploitability requires separate evidence.

## Features

| Area | Capability | Status |
| --- | --- | --- |
| HTTP | Checks CSP presence and broad expressions, HSTS presence on HTTPS and `max-age`, frame protection indicators, MIME sniffing protection, and referrer policy presence | Implemented |
| Cookies | Inspects `Set-Cookie` for HttpOnly, SameSite, and Secure on HTTPS | Implemented |
| TLS | Evaluates legacy protocol, certificate expiry, and hostname match from supplied fixture fields | Fixture only |
| Network | Optional Nmap adapter examines one requested loopback port and parses XML into structured service records | Parser and missing-binary behavior tested. Live execution unverified |
| Recon concepts | Produces example subdomain names and historical URL strings | Synthetic. No DNS enumeration or archive lookups |
| Findings | Assigns severity, evidence, OWASP category, remediation, and observation status | Implemented |
| Dashboard | Configures assessments, shows request progress, charts severity, displays findings, and links to reports | Implemented |
| Storage and reporting | Keeps assessment history, findings, configuration, and report metadata in SQLite. Exports HTML and JSON | Implemented |

## Dashboard

The dashboard combines assessment configuration, a severity chart, a findings table, and selectable history. The network badge displays the assessment status message. Structured service records and synthetic reconnaissance details are available in the API and JSON report.

![CyberRecon dashboard showing overview metrics, assessment settings, and severity counts](docs/assets/screenshots/dashboard.png)

The browser capture shows the severity counts. The animated chart and populated history did not render reliably during headless capture.

<details>
<summary>Generated HTML report</summary>

![Generated CyberRecon HTML report showing the live lab target, assessment summary, and findings](docs/assets/screenshots/report.png)

</details>

## Architecture

```mermaid
flowchart LR
    UI["React dashboard"] -->|"Vite /api proxy"| API["Flask REST API"]
    API --> VAL["Target validation"]
    VAL --> RUN["Assessment orchestration"]
    RUN --> HTTP["Live HTTP collector"]
    HTTP -->|"Revalidate redirect targets"| VAL
    RUN --> FIX["Fixture inputs"]
    HTTP --> HDR["Header and HSTS checks"]
    HTTP --> CK["Cookie checks"]
    FIX --> HDR
    FIX --> CK
    FIX --> TLS["TLS fixture checks"]
    RUN --> NMAP["Optional Nmap adapter"]
    HDR --> RISK["Rule findings and severity summary"]
    CK --> RISK
    TLS --> RISK
    RISK --> DB[("SQLite")]
    NMAP -->|"Service metadata"| DB
    DB --> REP["HTML and JSON generation"]
    REP -->|"Report metadata"| DB
    REP --> FILES["Local report files"]
    DB --> API
    FILES --> API
```

### Assessment lifecycle

```mermaid
sequenceDiagram
    participant UI as React dashboard
    participant API as Flask API
    participant V as Target validator
    participant DB as SQLite
    participant C as Collectors and rules
    participant R as Report generator
    UI->>API: POST /api/assessments
    API->>V: Validate target and loopback resolution
    alt Invalid target or request
        API-->>UI: 400 JSON error
    else Valid request
        API->>DB: Create running assessment
        API->>C: Fetch live response or load fixture inputs
        Note over C,V: Live collector revalidates redirects
        C-->>API: Findings, severity summary and optional network results
        alt Successful assessment
            API->>DB: Save findings and mark completed
            API->>R: Generate HTML and JSON
            API->>DB: Save report metadata
            API-->>UI: 201 with assessment
            UI->>API: Refresh history or download report
        else Handled assessment failure
            API->>DB: Mark failed
            API-->>UI: 422 JSON error
        end
    end
```

The API runs assessments synchronously. Live mode reads the final HTTP response after checking each redirect. Fixture mode supplies deterministic inputs to the same rules. The backend labels synthetic reconnaissance separately, aggregates finding severities, persists the results, and writes the reports. The browser uses the returned findings and summary to populate the table and chart.

## Security model

| Threat | Mitigation in source | Status or boundary |
| --- | --- | --- |
| Out-of-scope HTTP requests | Allowlist for `localhost`, `127.0.0.1`, and `::1`. Requires loopback resolution and HTTP(S) | Host-level policy. Use only owned lab endpoints. Connections resolve hostnames again |
| Redirects outside scope | Validates each destination and caps redirect following at three hops | Redirects within loopback can change ports |
| Shell or argument injection | Nmap runs with a fixed argument list, `shell=False`, and a validated host and parsed port from the API | Caller flags are unavailable. Binary resolution uses local PATH |
| Slow or oversized inputs | 64 KiB request limit, 1,000,000-byte final response body limit, four-second HTTP socket timeout, and 20-second Nmap subprocess timeout | Socket timeout is per operation. Assessments have no total request deadline |
| Malformed requests | Checks JSON object, target, and mode. Common errors return structured JSON | Nested fixture types and unexpected exceptions have incomplete coverage |
| SQL injection | Uses bound SQLite parameters | Implemented in the persistence layer |
| Report traversal or HTML injection | Generates filenames from integer IDs and a format allowlist, checks output containment on write, and escapes dynamic HTML | Assumes a trusted local report directory. Reports may retain cookie values and other raw evidence |

The Flask entry point binds to loopback with debug mode disabled. Keep the development services and generated reports local. The API has no authentication.

## OWASP mapping

Rules use two categories from OWASP Top 10 **2021**. These mappings describe the configuration issues the implemented rules cover.

| Category | Implemented checks | Assigned severity |
| --- | --- | --- |
| A05:2021 Security Misconfiguration | Missing or broad CSP, absent framing protection indicators, missing or invalid `nosniff`, missing referrer policy | Low or medium |
| A05:2021 Security Misconfiguration | Missing HttpOnly or SameSite, cookie parse exception | Low or medium |
| A02:2021 Cryptographic Failures | Missing HSTS on HTTPS, weak HSTS duration, missing Secure on HTTPS cookies | Low or medium |
| A02:2021 Cryptographic Failures | Legacy protocol, expired certificate, hostname mismatch supplied by TLS fixture | High |

## Technology stack

| Technology | Role |
| --- | --- |
| Python and Flask | REST routes, validation, rule execution, orchestration and report downloads |
| React and Recharts | Assessment form, findings, history and severity chart |
| Vite | Frontend development server, API proxy and production bundle |
| SQLite | Local persistence without a separate database service |
| Nmap | Optional single-port TCP service metadata |
| pytest and Vitest | Backend regression tests and frontend component smoke test |

## Repository structure

```text
CyberRecon/
├── backend/
│   ├── run.py                 Flask entry point
│   └── cyberrecon/
│       ├── app.py             API routes and orchestration
│       ├── config.py          Defaults and limits
│       ├── validation.py      Target scope checks
│       ├── fetcher.py         HTTP collection and redirects
│       ├── analyzers.py       HTTP, cookie and TLS fixture rules
│       ├── network.py         Nmap XML adapter and synthetic examples
│       ├── risk.py            Finding model and severity summary
│       ├── db.py              SQLite schema and persistence
│       └── reports.py         HTML and JSON export
├── demo/lab_app.py            Weak and hardened demonstration routes
├── frontend/                  React app, lockfile and Vite configuration
├── tests/                     pytest suite
├── docs/                      Engineering notes and documentation assets
├── requirements.txt           Python dependencies
└── LICENSE                    MIT license
```

## Quick start

Use Windows PowerShell with Git, Python, and Node.js with npm. The project was verified with Python 3.13.5 and Node 22.19.0. The locked jsdom version declares a Node 22 minimum of 22.22.2 within that release line.

From a PowerShell terminal:

```powershell
git clone https://github.com/git-aditya-1/CyberRecon.git
Set-Location CyberRecon
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python backend\run.py
```

If activation is blocked by PowerShell policy, use `.\.venv\Scripts\python.exe` for the install and startup commands. In a second terminal at the repository root, start the lab:

```powershell
.\.venv\Scripts\python.exe demo\lab_app.py
```

In a third terminal at the repository root, start the dashboard:

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

Open [the local dashboard](http://127.0.0.1:5173). Select **Live loopback service**, enter `http://127.0.0.1:5055/`, leave Nmap unchecked, and select **Run assessment**. The findings section provides links for both report formats. Try `/secure` for the hardened HTTP comparison. **Controlled fixture** mode with Nmap unchecked can run without the lab server.

Nmap is optional and is looked up on PATH. The verified setup uses the lab without it.

## API

| Method | Route | Inputs and behavior |
| --- | --- | --- |
| GET | `/api/health` | Service status |
| GET | `/api/assessments` | Lists saved assessments with findings and report metadata |
| POST | `/api/assessments` | JSON `target`, optional `mode` (`fixture` by default or `live`), optional `network_scan` (default false), optional fixture object with `headers`, `cookies`, and `tls`. Returns 201 on success |
| GET | `/api/assessments/{id}` | One assessment by integer ID |
| GET | `/api/assessments/{id}/reports/{format}` | Downloads `html` or `json` for the assessment |

See the [API reference](docs/API_DOCUMENTATION.md).

## Example assessment

The live lab at `http://127.0.0.1:5055/` returned HTTP 200 with six findings and two reports. The evidence below paraphrases the output and omits the cookie value.

| Finding | Severity | Evidence | Remediation |
| --- | --- | --- | --- |
| `HDR-CSP` | Medium | No Content-Security-Policy header | Define a restrictive CSP |
| `HDR-FRAME` | Medium | No X-Frame-Options or CSP `frame-ancestors` | Set CSP `frame-ancestors` and optionally X-Frame-Options |
| `COOKIE-HTTPONLY` | Medium | `lab_session` lacks HttpOnly | Mark session cookies HttpOnly |
| `HDR-NOSNIFF` | Low | No X-Content-Type-Options header | Set X-Content-Type-Options to `nosniff` |
| `HDR-REFERRER` | Low | No Referrer-Policy header | Set a restrictive Referrer-Policy |
| `COOKIE-SAMESITE` | Low | `lab_session` lacks SameSite | Set SameSite=Lax or Strict as compatible |

The subdomain and legacy URL examples accompanying this run came from the synthetic generator.

## Verification

The documentation refresh reran **21 pytest cases**, **one Vitest smoke test**, the **Vite production build**, and **Python syntax compilation** successfully. The previous dependency install reported zero npm audit findings. See the [test report](docs/TEST_REPORT.md) for the recorded run and build warnings.

```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
.\.venv\Scripts\python.exe -m pytest -q --basetemp=.test-tmp
.\.venv\Scripts\python.exe -m compileall -q backend demo
Push-Location frontend
npm.cmd test -- --run
npm.cmd run build
Pop-Location
```

## Engineering decisions

- **Flask and React** keep the assessment policy on the server and give the browser a focused role presenting requests, state, and findings.
- **SQLite** fits single-machine use and stores history without another service.
- **Separate collectors, rules, and exports** let tests exercise parsing, classification, persistence, and reports independently of live traffic.
- **Loopback scope** bounds the intended lab workflow. TLS fixtures make certificate cases reproducible, and synthetic reconnaissance illustrates the data flow without external requests.

## Limitations and roadmap

Current assessments run synchronously with request-level UI progress. TLS certificate checks use supplied fields, and browser smoke coverage is limited to the dashboard's initial controls and empty history. Header and cookie rules are heuristics. See [known limitations](docs/KNOWN_LIMITATIONS.md).

Potential improvements include stronger fixture schema validation, evidence redaction, pinned loopback connections, more browser coverage, and smaller frontend bundles.

## Documentation

- [Architecture](docs/ARCHITECTURE.md) and [security model](docs/SECURITY_MODEL.md)
- [API reference](docs/API_DOCUMENTATION.md) and [test report](docs/TEST_REPORT.md)
- [Known limitations](docs/KNOWN_LIMITATIONS.md) and [interview guide](docs/INTERVIEW_GUIDE.md)
- [Implementation plan](docs/IMPLEMENTATION_PLAN.md) and [progress tracker](docs/PROGRESS.md)

## Ethical use and license

Use CyberRecon only for local lab services you own or have explicit permission to assess. **Aditya Kumar** developed this independent implementation. A privately supplied academic reconnaissance project inspired the separation between configuration, orchestration, and results.

Released under the [MIT License](LICENSE).
