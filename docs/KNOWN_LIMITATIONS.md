# Known Limitations

- Nmap live discovery requires a separately installed `nmap.exe`; the current development host does not provide it.
- Assessments are synchronous and intended for one bounded laboratory target, not concurrent production scanning.
- TLS certificate analysis uses controlled fixtures; live mode currently evaluates transport-related response configuration but does not persist the entire peer certificate chain.
- Synthetic subdomain and historical URL examples demonstrate data flow only and are not live discoveries.
- Findings are deterministic configuration heuristics, not proof of exploitability and not a substitute for expert review.
- The dashboard has a smoke test; broader component and browser end-to-end coverage can be added.

