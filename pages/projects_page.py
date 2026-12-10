from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from pages.base_page import BasePage


class ProjectsPage(BasePage):
    NEW_PROJECT_BTN = (
        By.XPATH,
        "//button[contains(., 'New') or contains(., 'Add') or contains(., 'Create')][contains(., 'Project') or contains(., '+')] | //button[contains(., 'New Project') or contains(., 'Add Project') or contains(., 'Create Project')]",
    )
    PROJECT_NAME_INPUT = (
        By.XPATH,
        "//input[contains(@placeholder, 'Project') or contains(@placeholder, 'My App') or contains(@placeholder, 'Site') or @name='name' or preceding::label[contains(., 'Name')][1]]",
    )
    PROJECT_URL_INPUT = (
        By.XPATH,
        "//input[@type='url' or @name='url' or @name='targetUrl' or contains(@placeholder, 'http') or preceding::label[contains(., 'URL')][1]]",
    )
    SUBMIT_CREATE_BTN = (
        By.XPATH,
        "//form//button[@type='submit'] | //div[@role='dialog']//button[contains(., 'Create') or contains(., 'Save') or contains(., 'Add')] | //form//button[contains(., 'Create') or contains(., 'Add') or contains(., 'Save')]",
    )
    VALIDATION_ERROR = (
        By.XPATH,
        "//*[contains(@class, 'red') or contains(@class, 'rose') or contains(@class, 'error') or @role='alert'][string-length(normalize-space()) > 3]",
    )

    def open(self) -> None:
        self.navigate("/projects")
        self.wait_for_document_ready()

    def _open_create_form_if_needed(self) -> None:
        # Only click "+ New Project" if inputs are not already visible inline on the page
        visible_inputs = [
            el for el in self.driver.find_elements(*self.PROJECT_URL_INPUT) if el.is_displayed()
        ]
        if not visible_inputs:
            self.click(self.NEW_PROJECT_BTN, timeout=15)

    def create_project(self, name: str, target_url: str) -> None:
        self._open_create_form_if_needed()
        self.type_text(self.PROJECT_NAME_INPUT, name)
        self.type_text(self.PROJECT_URL_INPUT, target_url)
        self.click(self.SUBMIT_CREATE_BTN)
        card_locator = (By.XPATH, f"//*[contains(normalize-space(), '{name}')]")
        self.wait_visible(card_locator, timeout=20)

    def attempt_invalid_project(self, name: str, bad_url: str) -> str:
        self._open_create_form_if_needed()
        self.type_text(self.PROJECT_NAME_INPUT, name)
        self.type_text(self.PROJECT_URL_INPUT, bad_url)
        self.click(self.SUBMIT_CREATE_BTN)
        err = self.wait_visible(self.VALIDATION_ERROR, timeout=15)
        return err.text.strip()

    def open_project_details(self, project_name: str) -> None:
        details_btn = (
            By.XPATH,
            f"//*[contains(., '{project_name}')]/ancestor::*[.//a[contains(., 'Details & Test')] or .//button[contains(., 'Details & Test')]][1]//*[self::a or self::button][contains(., 'Details & Test')]",
        )
        self.click(details_btn, timeout=15)
        self.url_contains("/projects/", timeout=15)

    def delete_qa_projects(self, prefix: str = "QA ") -> int:
        self.open()
        deleted = 0
        while True:
            cards = self.driver.find_elements(
                By.XPATH,
                f"//*[starts-with(normalize-space(), '{prefix}')]/ancestor::*[.//button[contains(@aria-label, 'Delete') or contains(., 'Delete') or .//*[local-name()='svg']]][1]",
            )
            if not cards:
                break
            delete_btns = cards[0].find_elements(
                By.XPATH,
                ".//button[contains(@aria-label, 'Delete') or contains(@title, 'Delete') or contains(., 'Delete')]",
            )
            if not delete_btns:
                delete_btns = cards[0].find_elements(By.XPATH, ".//button")
            if not delete_btns:
                break
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", delete_btns[-1])
            delete_btns[-1].click()
            try:
                alert = self.driver.switch_to.alert
                alert.accept()
            except Exception:
                confirm_btns = self.driver.find_elements(
                    By.XPATH, "//div[@role='dialog']//button[contains(., 'Delete') or contains(., 'Confirm')]"
                )
                if confirm_btns:
                    confirm_btns[0].click()
            self.wait.until(EC.staleness_of(cards[0]))
            deleted += 1
        return deleted
