from selenium.webdriver.common.by import By
from pages.base_page import BasePage


class LoginPage(BasePage):
    DEMO_LOGIN_BTN = (By.XPATH, "//button[contains(., 'Continue with Demo Account')]")
    EMAIL_INPUT = (
        By.XPATH,
        "//input[@type='email' or @name='email' or contains(@placeholder, 'email') or contains(@placeholder, 'Email') or preceding::label[contains(., 'Email')][1]]",
    )
    PASSWORD_INPUT = (
        By.XPATH,
        "//input[@type='password' or @name='password' or preceding::label[contains(., 'Password')][1]]",
    )
    # Match either type='submit' OR primary form action button excluding Demo Login / OAuth buttons
    SUBMIT_BTN = (
        By.XPATH,
        "//form//button[@type='submit'] | //form//button[not(contains(., 'Demo')) and not(contains(., 'Forgot')) and not(contains(., 'Show')) and not(contains(., 'Hide'))][last()]",
    )
    REGISTER_LINK = (
        By.XPATH,
        "//a[contains(., 'Register') or contains(., 'Sign up') or contains(., 'Create an account')] | //button[contains(., 'Register') or contains(., 'Sign up')]",
    )
    FORGOT_PWD_LINK = (By.XPATH, "//a[contains(., 'Forgot')] | //button[contains(., 'Forgot')]")
    NAME_INPUT = (
        By.XPATH,
        "//input[@name='name' or @name='fullName' or contains(@placeholder, 'Name') or contains(@placeholder, 'name') or preceding::label[contains(., 'Name')][1]]",
    )
    ERROR_BANNER = (
        By.XPATH,
        "//*[contains(@class, 'red') or contains(@class, 'rose') or contains(@class, 'error') or contains(@class, 'danger') or @role='alert'][string-length(normalize-space()) > 3]",
    )
    SUCCESS_NOTICE = (
        By.XPATH,
        "//*[contains(@class, 'green') or contains(@class, 'emerald') or contains(@class, 'teal') or contains(@class, 'success') or contains(translate(., 'SENT', 'sent'), 'sent') or contains(translate(., 'RESET', 'reset'), 'reset') or contains(translate(., 'CHECK', 'check'), 'check your email')][string-length(normalize-space()) > 5]",
    )

    def open(self) -> None:
        self.navigate("/login")

    def login_with_demo_account(self) -> None:
        self.click(self.DEMO_LOGIN_BTN)
        self.url_contains("/dashboard", timeout=30)

    def login_with_credentials(self, email: str, password: str) -> None:
        self.type_text(self.EMAIL_INPUT, email)
        self.type_text(self.PASSWORD_INPUT, password)
        self.click(self.SUBMIT_BTN)

    def register_new_user(self, name: str, email: str, password: str) -> None:
        if "/register" not in self.driver.current_url:
            try:
                self.click(self.REGISTER_LINK, timeout=5)
            except Exception:
                self.navigate("/register")
        self.type_text(self.NAME_INPUT, name)
        self.type_text(self.EMAIL_INPUT, email)
        self.type_text(self.PASSWORD_INPUT, password)
        self.click(self.SUBMIT_BTN)
        self.url_contains("/dashboard", timeout=30)

    def submit_forgot_password(self, email: str) -> str:
        try:
            self.click(self.FORGOT_PWD_LINK, timeout=5)
        except Exception:
            self.navigate("/forgot-password")
        self.type_text(self.EMAIL_INPUT, email)
        self.click(self.SUBMIT_BTN)
        notice = self.wait_visible(self.SUCCESS_NOTICE, timeout=15)
        return notice.text.strip()

    def get_error_text(self) -> str:
        banner = self.wait_visible(self.ERROR_BANNER, timeout=15)
        return banner.text.strip()
