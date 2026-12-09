# REST API

Base path: `/api`. JSON errors use `{"error":{"code":"...","message":"..."}}`.

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Service health |
| GET | `/assessments` | Assessment history with findings and report metadata |
| POST | `/assessments` | Validate and execute a controlled assessment |
| GET | `/assessments/{id}` | One assessment |
| GET | `/assessments/{id}/reports/{json|html}` | Download report |

Example request:

```json
{"target":"http://127.0.0.1:5055","mode":"fixture","network_scan":false}
```

`mode` is `fixture` or `live`. Fixture mode accepts an optional `fixture` object with `headers`, `cookies`, and `tls` keys for deterministic tests. Targets outside loopback are always rejected regardless of mode.

