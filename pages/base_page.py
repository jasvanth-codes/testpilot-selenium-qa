import json
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import config


class BasePage:
    def __init__(self, driver, timeout: int = config.DEFAULT_TIMEOUT):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def navigate(self, path: str) -> None:
        url = f"{config.FRONTEND_URL}{path}" if path.startswith("/") else path
        self.driver.get(url)
        self.wait_for_document_ready()

    def wait_for_document_ready(self) -> None:
        self.wait.until(lambda d: d.execute_script("return document.readyState") == "complete")

    def wait_visible(self, locator, timeout: int = None):
        w = WebDriverWait(self.driver, timeout) if timeout else self.wait
        return w.until(EC.visibility_of_element_located(locator))

    def wait_clickable(self, locator, timeout: int = None):
        w = WebDriverWait(self.driver, timeout) if timeout else self.wait
        return w.until(EC.element_to_be_clickable(locator))

    def click(self, locator, timeout: int = None) -> None:
        el = self.wait_clickable(locator, timeout)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", el)
        el.click()

    def type_text(self, locator, text: str, clear: bool = True) -> None:
        el = self.wait_visible(locator)
        if clear:
            el.clear()
        el.send_keys(text)

    def url_contains(self, fragment: str, timeout: int = None) -> bool:
        w = WebDriverWait(self.driver, timeout) if timeout else self.wait
        return w.until(EC.url_contains(fragment))

    def get_severe_console_errors(self) -> list[str]:
        errors = []
        try:
            for entry in self.driver.get_log("browser"):
                if entry.get("level") == "SEVERE":
                    msg = entry.get("message", "")
                    if "favicon.ico" not in msg:
                        errors.append(msg)
        except Exception:
            pass
        return errors

    def get_http_500_responses(self) -> list[dict]:
        failures = []
        try:
            for entry in self.driver.get_log("performance"):
                message = json.loads(entry["message"])["message"]
                if message.get("method") == "Network.responseReceived":
                    resp = message.get("params", {}).get("response", {})
                    status = resp.get("status", 0)
                    if status >= 500:
                        failures.append({"url": resp.get("url"), "status": status})
        except Exception:
            pass
        return failures

    def has_horizontal_overflow(self) -> bool:
        return self.driver.execute_script(
            "return document.documentElement.scrollWidth > document.documentElement.clientWidth;"
        )
