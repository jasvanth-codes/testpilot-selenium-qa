import pytest
from pages.base_page import BasePage
from pages.login_page import LoginPage
from pages.projects_page import ProjectsPage


VIEWPORTS = [
    ("desktop_1440x900", 1440, 900),
    ("mobile_390x844", 390, 844),
]


@pytest.mark.responsive
class TestResponsiveAndCleanup:
    @pytest.mark.parametrize("label,width,height", VIEWPORTS)
    def test_login_no_horizontal_overflow(self, driver, label, width, height):
        driver.set_window_size(width, height)
        page = LoginPage(driver)
        page.open()
        assert not page.has_horizontal_overflow(), f"Horizontal overflow detected on /login at {label}"

    @pytest.mark.parametrize("label,width,height", VIEWPORTS)
    def test_dashboard_no_horizontal_overflow(self, authenticated_driver, label, width, height):
        authenticated_driver.set_window_size(width, height)
        page = BasePage(authenticated_driver)
        page.navigate("/dashboard")
        assert not page.has_horizontal_overflow(), f"Horizontal overflow detected on /dashboard at {label}"
        # Restore desktop viewport
        authenticated_driver.set_window_size(1440, 900)

    def test_cleanup_temporary_qa_projects(self, authenticated_driver):
        projects = ProjectsPage(authenticated_driver)
        deleted_count = projects.delete_qa_projects(prefix="QA ")
        assert deleted_count >= 0
