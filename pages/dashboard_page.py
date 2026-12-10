from selenium.webdriver.common.by import By
from pages.base_page import BasePage


class DashboardPage(BasePage):
    SIGN_OUT_BTN = (
        By.XPATH,
        "//button[contains(., 'Sign Out') or contains(., 'Logout') or contains(., 'Log out')]",
    )
    PROFILE_MENU_TRIGGER = (
        By.XPATH,
        "//header//button[last()] | //aside//button[contains(., '@') or contains(., 'Demo')]",
    )

    def sign_out(self) -> None:
        try:
            self.click(self.SIGN_OUT_BTN, timeout=5)
        except Exception:
            self.click(self.PROFILE_MENU_TRIGGER, timeout=5)
            self.click(self.SIGN_OUT_BTN, timeout=10)
        self.url_contains("/login", timeout=15)
