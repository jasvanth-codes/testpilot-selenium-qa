import time
import pytest
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage


@pytest.mark.auth
class TestAuthLifecycle:
    def test_demo_account_login(self, driver):
        login_page = LoginPage(driver)
        login_page.open()
        login_page.login_with_demo_account()
        assert "/dashboard" in driver.current_url

    def test_live_registration_and_sign_out(self, driver):
        ts = int(time.time())
        email = f"qa_sel_{ts}@example.com"
        login_page = LoginPage(driver)
        dashboard = DashboardPage(driver)

        login_page.open()
        login_page.register_new_user(
            name=f"QA Selenium {ts}",
            email=email,
            password="QaPassword123!",
        )
        assert "/dashboard" in driver.current_url

        dashboard.sign_out()
        assert "/login" in driver.current_url

    def test_invalid_login_shows_error_banner(self, driver):
        login_page = LoginPage(driver)
        login_page.open()
        login_page.login_with_credentials("nonexistent_qa_user@example.com", "WrongPass999!")
        error_msg = login_page.get_error_text()
        assert len(error_msg) > 0

    def test_forgot_password_confirmation_notice(self, driver):
        login_page = LoginPage(driver)
        login_page.open()
        notice_text = login_page.submit_forgot_password("qa_recovery_check@example.com")
        assert len(notice_text) > 0
