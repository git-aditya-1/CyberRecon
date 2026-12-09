# Security Model

## Trust boundaries

All request JSON, target URLs, response headers, cookies, service banners, and report content are untrusted. SQLite files and generated reports remain local. The loopback laboratory is the only authorized live assessment scope.

## Controls

- Accept only HTTP(S), an explicit loopback hostname, valid ports, and no URL credentials/fragments.
- Resolve hostnames and require every address to be loopback; repeat validation for every redirect.
- Bound redirect count, connect/read timeout, response size, request body size, and Nmap duration.
- Invoke Nmap with a fixed executable and argv list, `shell=False`, one validated port, and no user flags.
- Construct report names from integer database IDs, resolve paths, escape all HTML, and serve only known formats.
- Use parameterized SQL and structured JSON errors. API responses receive CSP, nosniff, and frame denial.
- Do not implement exploitation, credential attacks, takeover checks, evasion, destructive actions, or external scanning.

## Limitations

Loopback processes remain locally trusted enough to answer requests; a malicious local service could consume the configured response/time budget. DNS rebinding is reduced by resolution checks, while the actual connection uses the already validated literal/localhost hostname. For stronger isolation, connect to the validated numeric address and separately control TLS SNI.

