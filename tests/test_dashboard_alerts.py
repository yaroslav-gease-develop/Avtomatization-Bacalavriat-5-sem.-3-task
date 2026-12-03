from decimal import Decimal

import allure
import pytest

from ui_tests.pages.dashboard_page import DashboardPage
from ui_tests.test_data import HIGH_NOTIFICATION_THRESHOLD, LOW_NOTIFICATION_THRESHOLD


@allure.title("Счётчик тревог увеличивается на единицу ({param_id})")
@pytest.mark.parametrize(
    "glucose_value",
    [
        pytest.param(LOW_NOTIFICATION_THRESHOLD, id="low-boundary"),
        pytest.param(HIGH_NOTIFICATION_THRESHOLD, id="high-boundary"),
    ],
)
def test_dashboard_adds_one_alert(dashboard: DashboardPage, glucose_value: Decimal):
    initial_alerts_count = dashboard.read_alerts_count()

    dashboard.send_glucose(glucose_value)

    expected_alerts_count = initial_alerts_count + 1
    dashboard.expect_alerts_count(expected_alerts_count)


@allure.title("Высокая глюкоза добавляет тревогу к уже существующей")
def test_dashboard_adds_one_alert_to_nonempty_list(dashboard_with_existing_alert: DashboardPage):
    initial_alerts_count = dashboard_with_existing_alert.read_alerts_count()

    dashboard_with_existing_alert.send_glucose(HIGH_NOTIFICATION_THRESHOLD)

    expected_alerts_count = initial_alerts_count + 1
    dashboard_with_existing_alert.expect_alerts_count(expected_alerts_count)
