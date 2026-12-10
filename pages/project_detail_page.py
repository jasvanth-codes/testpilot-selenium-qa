import os
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from pages.base_page import BasePage
import config


class ProjectDetailPage(BasePage):
    RUN_SCAN_BTN = (
        By.XPATH,
        "//button[contains(., 'Run') and (contains(., 'Scan') or contains(., 'Test') or contains(., 'Audit'))]",
    )
    EXPORT_PDF_BTN = (
        By.XPATH,
        "//button[contains(., 'PDF') or contains(., 'Export') or contains(., 'Download')]",
    )
    VISUAL_TABS = (
        By.XPATH,
        "//button[contains(., 'Screenshot') or contains(., 'Preview') or contains(., 'Visual') or contains(., 'Viewport')]",
    )

    def run_24_point_scan(self) -> None:
        # Capture baseline text/counts before starting the scan
        before_text = self.driver.find_element(By.TAG_NAME, "body").text
        self.click(self.RUN_SCAN_BTN, timeout=20)

        def _scan_finished(drv):
            body = drv.find_element(By.TAG_NAME, "body").text
            # Ensure scanning spinner/loading state has completed
            in_progress = any(
                phrase in body.lower()
                for phrase in ("scanning...", "running scan", "analyzing...", "in progress")
            )
            if in_progress:
                return False
            # Wait until new scan results appear (24 checks or updated Passed/Failed metrics)
            has_results = ("Passed" in body and "Failed" in body) and (
                body != before_text or "/ 24" in body or "24" in body
            )
            return has_results

        WebDriverWait(self.driver, config.SCAN_TIMEOUT).until(_scan_finished)

    def get_scan_summary_text(self) -> str:
        return self.driver.find_element(By.TAG_NAME, "body").text

    def verify_rendered_screenshots(self, timeout: int = 20) -> dict:
        tabs = [t for t in self.driver.find_elements(*self.VISUAL_TABS) if t.is_displayed()]
        if tabs:
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", tabs[0])
            tabs[0].click()

        deadline = time.time() + timeout
        loaded_images = []
        while time.time() < deadline:
            loaded_images = self.driver.execute_script(
                """
                return Array.from(document.querySelectorAll('img')).map(img => ({
                    complete: img.complete,
                    width: img.naturalWidth,
                    height: img.naturalHeight,
                    alt: img.alt || '',
                    srcPrefix: (img.currentSrc || img.src || '').slice(0, 60)
                })).filter(m => m.complete && m.width >= 100);
                """
            )
            if loaded_images:
                break

        body_text = self.driver.find_element(By.TAG_NAME, "body").text
        has_viewport_labels = any(
            lbl in body_text for lbl in ("Desktop", "Mobile", "1440", "390", "Screenshot", "Preview", "Audit", "Check")
        )
        return {
            "loaded_images": loaded_images,
            "has_viewport_section": has_viewport_labels,
            "url": self.driver.current_url,
            "body_snippet": body_text[:400],
        }

    def download_and_verify_pdf(self, timeout: int = 30) -> str:
        before = set(os.listdir(config.DOWNLOADS_DIR))
        self.click(self.EXPORT_PDF_BTN, timeout=15)

        deadline = time.time() + timeout
        while time.time() < deadline:
            current = set(os.listdir(config.DOWNLOADS_DIR))
            new_files = [f for f in (current - before) if not f.endswith(".crdownload")]
            if new_files:
                pdf_path = os.path.join(config.DOWNLOADS_DIR, new_files[0])
                if os.path.getsize(pdf_path) > 100:
                    with open(pdf_path, "rb") as f:
                        header = f.read(5)
                    if header == b"%PDF-":
                        return pdf_path
        raise AssertionError("PDF report did not download or did not begin with %PDF- magic bytes.")
