import ipaddress
import socket
from dataclasses import dataclass
from urllib.parse import urlsplit


class TargetValidationError(ValueError):
    pass


@dataclass(frozen=True)
class ValidatedTarget:
    url: str
    hostname: str
    port: int


ALLOWED_HOSTS = {"localhost", "127.0.0.1", "::1"}


def validate_target(value: object) -> ValidatedTarget:
    if not isinstance(value, str) or not value.strip() or len(value) > 2048:
        raise TargetValidationError("target must be a non-empty URL")
    raw = value.strip()
    try:
        parsed = urlsplit(raw)
        port = parsed.port
    except ValueError as exc:
        raise TargetValidationError("target contains an invalid port or address") from exc
    if parsed.scheme not in {"http", "https"}:
        raise TargetValidationError("only http and https targets are supported")
    if not parsed.hostname or parsed.hostname.lower() not in ALLOWED_HOSTS:
        raise TargetValidationError("target must use an allowlisted loopback hostname")
    if parsed.username or parsed.password or parsed.fragment:
        raise TargetValidationError("credentials and fragments are not allowed")
    hostname = parsed.hostname.lower()
    try:
        addresses = {item[4][0].split("%")[0] for item in socket.getaddrinfo(hostname, None)}
    except socket.gaierror as exc:
        raise TargetValidationError("target hostname cannot be resolved") from exc
    if not addresses or any(not ipaddress.ip_address(addr).is_loopback for addr in addresses):
        raise TargetValidationError("target resolution escaped the loopback boundary")
    effective_port = port or (443 if parsed.scheme == "https" else 80)
    if not 1 <= effective_port <= 65535:
        raise TargetValidationError("target port is outside the valid range")
    return ValidatedTarget(raw, hostname, effective_port)

