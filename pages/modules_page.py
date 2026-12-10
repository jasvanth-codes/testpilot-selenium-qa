from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from pages.base_page import BasePage


class ModulesPage(BasePage):
    PLAN_HEADINGS = (
        By.XPATH,
        "//h2 | //h3 | //*[contains(text(), '$0') or contains(text(), '$19') or contains(text(), '$29') or contains(text(), '$49') or contains(text(), '$99') or contains(text(), '/mo')]",
    )
    BILLING_TOGGLE = (
        By.XPATH,
        "//button[contains(., 'Annual') or contains(., 'Yearly') or contains(., 'Monthly') or @role='switch']",
    )
    SETTINGS_CONTROLS = (
        By.XPATH,
        "//input | //select | //textarea | //button[@role='switch'] | //button[contains(., 'Save') or contains(., 'Update')]",
    )

    def open_module(self, route: str) -> None:
        self.navigate(route)
        WebDriverWait(self.driver, 15).until(
            lambda d: len(d.find_element(By.TAG_NAME, "body").text.strip()) > 30
        )

    def toggle_subscription_billing(self) -> tuple[str, str]:
        WebDriverWait(self.driver, 15).until(lambda d: len(d.find_elements(*self.BILLING_TOGGLE)) > 0)
        before_text = self.driver.find_element(By.TAG_NAME, "body").text
        toggles = self.driver.find_elements(*self.BILLING_TOGGLE)
        # Click the 'Annual'/'Yearly' button if two buttons exist, or the switch itself
        annual_btns = [t for t in toggles if "annual" in t.text.lower() or "year" in t.text.lower()]
        target = annual_btns[0] if annual_btns else toggles[0]
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", target)
        target.click()
        after_text = self.driver.find_element(By.TAG_NAME, "body").text
        return before_text, after_text

    def get_subscription_plan_count(self) -> int:
        WebDriverWait(self.driver, 15).until(lambda d: len(d.find_elements(*self.PLAN_HEADINGS)) >= 2)
        return len(self.driver.find_elements(*self.PLAN_HEADINGS))

    def get_settings_control_count(self) -> int:
        WebDriverWait(self.driver, 15).until(lambda d: len(d.find_elements(*self.SETTINGS_CONTROLS)) >= 1)
        return len(self.driver.find_elements(*self.SETTINGS_CONTROLS))
