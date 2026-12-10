import os
import time
import requests

FRONTEND_URL = "https://testpilot-v3.netlify.app"
API_BASE_URL = "https://testpilot-api-kci4.onrender.com/api"

DEFAULT_TIMEOUT = 20
SCAN_TIMEOUT = 120
COLD_START_TIMEOUT = 65

REPORTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports")
SCREENSHOTS_DIR = os.path.join(REPORTS_DIR, "screenshots")
DOWNLOADS_DIR = os.path.join(REPORTS_DIR, "downloads")
JSON_REPORT_PATH = os.path.join(REPORTS_DIR, "testpilot_qa_results.json")

TARGET_SCAN_URL = "https://www.saucedemo.com/"
SSRF_BLOCKED_URLS = [
    "http://localhost:5000",
    "http://127.0.0.1",
]

SIDEBAR_ROUTES = [
    "/dashboard",
    "/projects",
    "/uptime",
    "/issues",
    "/ai-analyzer",
    "/analytics",
    "/visual-regression",
    "/team",
    "/subscription",
    "/settings",
]


def ensure_directories() -> None:
    os.makedirs(REPORTS_DIR, exist_ok=True)
    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
    os.makedirs(DOWNLOADS_DIR, exist_ok=True)


def warmup_render_backend(max_wait: int = COLD_START_TIMEOUT) -> dict:
    deadline = time.time() + max_wait
    last_error = None
    while time.time() < deadline:
        try:
            resp = requests.get(f"{API_BASE_URL}/health", timeout=15)
            if resp.status_code == 200:
                payload = resp.json()
                if payload.get("dbState") == "connected" or payload.get("status") == "ok":
                    return {"status_code": resp.status_code, "payload": payload, "headers": dict(resp.headers)}
        except Exception as exc:
            last_error = str(exc)
    raise RuntimeError(f"Render backend did not warm up within {max_wait}s. Last error: {last_error}")
