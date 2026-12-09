# Architecture

```mermaid
flowchart LR
  U[React dashboard] -->|JSON REST| A[Flask API]
  A --> V[Scope validator]
  V --> F[Redirect-safe HTTP collector]
  V --> N[Bounded Nmap adapter]
  A --> X[Header, cookie and TLS analyzers]
  X --> R[Risk classifier]
  R --> D[(SQLite)]
  R --> P[HTML and JSON reports]
  L[Controlled local lab] --> F
```

The browser is a presentation client. Flask owns validation, orchestration, classification, storage, and report access. Every live target passes through canonical URL validation before traffic; redirects are revalidated. The Nmap adapter has a fixed flag set, receives only a validated loopback host and integer port, uses no shell, and has a timeout.

Assessments run synchronously because the bounded local fixture completes quickly. `running`, `completed`, and `failed` states are persisted, leaving a clean seam for a future local job queue. Analysis modules emit a common finding shape so the API, database, reports, and dashboard share terminology.

The supplied reference's React-to-orchestrator-to-tool workflow informed this layering. Its real-domain commands, shell interpolation, takeover tooling, screenshots, identities, and results were intentionally excluded.

