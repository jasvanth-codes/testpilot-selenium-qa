import json
import os
import time
from datetime import datetime, timezone
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

import config
from pages.login_page import LoginPage


def _build_chrome_options(headless: bool = True) -> Options:
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,900")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--log-level=3")
    options.set_capability("goog:loggingPrefs", {"browser": "ALL", "performance": "ALL"})

    prefs = {
        "download.default_directory": config.DOWNLOADS_DIR,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "plugins.always_open_pdf_externally": True,
    }
    options.add_experimental_option("prefs", prefs)
    return options


@pytest.fixture(scope="session", autouse=True)
def suite_setup():
    config.ensure_directories()
    return config.warmup_render_backend()


@pytest.fixture(scope="function")
def driver():
    drv = webdriver.Chrome(options=_build_chrome_options(headless=True))
    drv.set_page_load_timeout(45)
    yield drv
    drv.quit()


@pytest.fixture(scope="class")
def authenticated_driver():
    drv = webdriver.Chrome(options=_build_chrome_options(headless=True))
    drv.set_page_load_timeout(45)
    login_page = LoginPage(drv)
    login_page.open()
    login_page.login_with_demo_account()
    yield drv
    drv.quit()


_TEST_RESULTS = []
_SUITE_START = time.time()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()

    if rep.when == "call":
        screenshot_path = None
        if rep.failed:
            drv = item.funcargs.get("driver") or item.funcargs.get("authenticated_driver")
            if drv:
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                safe_name = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in item.name)
                screenshot_path = os.path.join(config.SCREENSHOTS_DIR, f"FAIL_{safe_name}_{ts}.png")
                try:
                    drv.save_screenshot(screenshot_path)
                except Exception:
                    screenshot_path = None

        _TEST_RESULTS.append({
            "nodeid": item.nodeid,
            "name": item.name,
            "outcome": rep.outcome,
            "duration_sec": round(rep.duration, 2),
            "error": str(rep.longrepr) if rep.failed else None,
            "screenshot": screenshot_path,
        })


def pytest_sessionfinish(session, exitstatus):
    total = len(_TEST_RESULTS)
    passed = sum(1 for r in _TEST_RESULTS if r["outcome"] == "passed")
    failed = sum(1 for r in _TEST_RESULTS if r["outcome"] == "failed")
    skipped = sum(1 for r in _TEST_RESULTS if r["outcome"] == "skipped")

    summary = {
        "application": "TestPilot SaaS",
        "frontend_url": config.FRONTEND_URL,
        "backend_url": config.API_BASE_URL,
        "executed_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_duration_sec": round(time.time() - _SUITE_START, 2),
        "metrics": {
            "total": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "pass_rate_pct": round((passed / total * 100), 1) if total else 0.0,
        },
        "results": _TEST_RESULTS,
    }
    config.ensure_directories()
    with open(config.JSON_REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

