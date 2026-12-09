from pathlib import Path


class Config:
    SECRET_KEY = "development-only-change-me"
    DATABASE = str(Path(__file__).resolve().parents[2] / "instance" / "cyberrecon.db")
    REPORT_DIR = str(Path(__file__).resolve().parents[2] / "artifacts" / "reports")
    MAX_CONTENT_LENGTH = 64 * 1024
    JSON_SORT_KEYS = False
    FETCH_TIMEOUT = 4.0
    MAX_RESPONSE_BYTES = 1_000_000
    NMAP_TIMEOUT = 20

