import pytest
import config
from pages.modules_page import ModulesPage


@pytest.mark.modules
class TestAllModules:
    @pytest.mark.parametrize("route", config.SIDEBAR_ROUTES)
    def test_sidebar_route_health_and_zero_errors(self, authenticated_driver, route):
        modules = ModulesPage(authenticated_driver)
        # Flush prior browser and network logs before navigating
        authenticated_driver.get_log("browser")
        authenticated_driver.get_log("performance")

        modules.open_module(route)
        assert route in authenticated_driver.current_url

        severe_errors = modules.get_severe_console_errors()
        assert len(severe_errors) == 0, f"SEVERE console errors on {route}: {severe_errors}"

        http_500s = modules.get_http_500_responses()
        assert len(http_500s) == 0, f"HTTP 5xx errors on {route}: {http_500s}"

    def test_subscription_plans_and_billing_toggle(self, authenticated_driver):
        modules = ModulesPage(authenticated_driver)
        modules.open_module("/subscription")

        plan_count = modules.get_subscription_plan_count()
        assert plan_count >= 2, f"Expected multiple pricing plan cards on /subscription, found {plan_count}"

        before_text, after_text = modules.toggle_subscription_billing()
        assert before_text != after_text, "Monthly/Annual toggle did not update pricing UI"

    def test_settings_controls_rendered(self, authenticated_driver):
        modules = ModulesPage(authenticated_driver)
        modules.open_module("/settings")

        controls = modules.get_settings_control_count()
        assert controls >= 1, "Expected interactive inputs or toggles on /settings"
