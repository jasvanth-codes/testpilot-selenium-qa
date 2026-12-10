import pytest
import requests
import config
from pages.base_page import BasePage


@pytest.mark.infra
class TestInfraAndRouting:
    def test_backend_health_and_mongodb(self, suite_setup):
        assert suite_setup["status_code"] == 200
        payload = suite_setup["payload"]
        assert payload.get("dbState") == "connected", f"Unexpected DB state: {payload}"

    def test_security_headers_and_cors(self):
        resp = requests.options(
            f"{config.API_BASE_URL}/health",
            headers={
                "Origin": config.FRONTEND_URL,
                "Access-Control-Request-Method": "GET",
            },
            timeout=15,
        )
        assert resp.status_code in (200, 204)
        allow_origin = resp.headers.get("Access-Control-Allow-Origin", "")
        assert allow_origin in ("*", config.FRONTEND_URL), f"CORS mismatch: {allow_origin}"

        fe_resp = requests.get(config.FRONTEND_URL, timeout=15)
        assert fe_resp.status_code == 200
        headers_lower = {k.lower(): v for k, v in fe_resp.headers.items()}
        assert any(
            h in headers_lower
            for h in ("x-frame-options", "content-security-policy", "strict-transport-security", "x-content-type-options")
        ), f"Missing expected security headers: {list(headers_lower.keys())}"

    @pytest.mark.parametrize("spa_route", ["/login", "/reset-password", "/verify-email"])
    def test_spa_direct_route_reloads(self, driver, spa_route):
        page = BasePage(driver)
        page.navigate(spa_route)
        assert "404" not in driver.title
        body = driver.find_element("tag name", "body").text.strip()
        assert len(body) > 20, f"Blank SPA render on direct reload of {spa_route}"
