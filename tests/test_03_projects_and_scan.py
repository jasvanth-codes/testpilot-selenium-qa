import time
import pytest
import config
from pages.projects_page import ProjectsPage
from pages.project_detail_page import ProjectDetailPage


@pytest.mark.scan
class TestProjectsAndScan:
    project_name = f"QA SauceDemo {int(time.time())}"

    def test_create_project_and_run_24_point_scan(self, authenticated_driver):
        projects = ProjectsPage(authenticated_driver)
        detail = ProjectDetailPage(authenticated_driver)

        projects.open()
        projects.create_project(self.project_name, config.TARGET_SCAN_URL)
        projects.open_project_details(self.project_name)

        detail.run_24_point_scan()
        summary = detail.get_scan_summary_text()
        assert "Passed" in summary and "Failed" in summary, "Passed/Failed 24-point check counters not rendered"

        visual_state = detail.verify_rendered_screenshots()
        assert (
            len(visual_state["loaded_images"]) >= 1 or visual_state["has_viewport_section"]
        ), f"Neither preview images nor Desktop/Mobile viewport section rendered: {visual_state}"

        pdf_file = detail.download_and_verify_pdf()
        assert pdf_file.endswith(".pdf")

    @pytest.mark.parametrize("blocked_url", config.SSRF_BLOCKED_URLS)
    def test_ssrf_url_blocking(self, authenticated_driver, blocked_url):
        projects = ProjectsPage(authenticated_driver)
        projects.open()
        err_text = projects.attempt_invalid_project(f"QA SSRF {int(time.time())}", blocked_url)
        assert any(
            kw in err_text.lower()
            for kw in ("localhost", "private", "internal", "blocked", "invalid", "not allowed", "forbidden")
        ), f"Unexpected SSRF validation message for {blocked_url}: {err_text}"
