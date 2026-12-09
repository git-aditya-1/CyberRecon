import http.client
from urllib.parse import urljoin, urlsplit

from .validation import validate_target


class FetchError(RuntimeError):
    pass


def safe_fetch(url, timeout=4.0, max_bytes=1_000_000, max_redirects=3):
    current = url
    for _ in range(max_redirects + 1):
        target = validate_target(current)
        parsed = urlsplit(current)
        connection_cls = http.client.HTTPSConnection if parsed.scheme == "https" else http.client.HTTPConnection
        connection = connection_cls(target.hostname, target.port, timeout=timeout)
        try:
            path = parsed.path or "/"
            if parsed.query:
                path += "?" + parsed.query
            connection.request("GET", path, headers={"User-Agent": "CyberRecon/1.0", "Accept": "text/html,*/*;q=0.1"})
            response = connection.getresponse()
            headers = response.getheaders()
            if response.status in {301, 302, 303, 307, 308}:
                location = response.getheader("Location")
                if not location:
                    raise FetchError("redirect response omitted Location")
                current = urljoin(current, location)
                validate_target(current)
                response.read(1024)
                continue
            body = response.read(max_bytes + 1)
            if len(body) > max_bytes:
                raise FetchError("response exceeded configured size limit")
            return {"url": current, "status": response.status, "headers": dict(headers), "set_cookies": [v for k, v in headers if k.lower() == "set-cookie"], "bytes": len(body)}
        except OSError as exc:
            raise FetchError(f"loopback service could not be reached: {exc}") from exc
        finally:
            connection.close()
    raise FetchError("redirect limit exceeded")

