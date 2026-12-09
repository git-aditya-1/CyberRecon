# Test Report

## README verification

On 9 December 2026, a second run passed 21 pytest cases, one Vitest smoke test, the Vite production build, and Python syntax compilation. A live assessment submitted through the Vite API proxy completed against the controlled lab and generated both report formats. Both download routes responded successfully through the proxy. The bundle-size warning persisted. The audit result below is from the original dependency install.

## Original verification

Verified on Windows 11 with Python 3.13.5 and Node 22.19.0 on 9 December 2026 (Asia/Calcutta).

| Check | Actual result |
|---|---|
| Backend/API/security suite | 21 passed in 0.28s |
| React component smoke test | 1 file, 1 test passed in 2.92s |
| Vite production build | 616 modules transformed; build succeeded in 2.15s |
| Live integration | Health `ok`; lab assessment `completed`; HTTP 200; 6 findings; 2 reports |
| Npm audit | 0 vulnerabilities reported during install |

Backend command (plugin autoload disabled because the global environment contains an incompatible unrelated `pytest-asyncio` plugin):

```powershell
New-Item -ItemType Directory -Force .test-tmp | Out-Null
$env:PYTHONPATH = "backend"
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = "1"
python -m pytest -q --basetemp=.test-tmp
```

Frontend commands:

```powershell
Set-Location frontend
cmd /c npm test -- --run
cmd /c npm run build
```

The build emitted a non-failing warning that its single JavaScript chunk is 592.51 kB (176.24 kB gzip). Route-level splitting is a future performance improvement. Npm also warned that the latest jsdom declares a slightly newer Node 22 minor version; the actual smoke test passed on Node 22.19.0.

The live smoke test started the controlled Flask lab on `127.0.0.1:5055` and API on `127.0.0.1:5000`, submitted a live assessment, verified persisted findings/report metadata, and stopped both processes.
