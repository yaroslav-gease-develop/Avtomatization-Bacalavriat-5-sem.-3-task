from decimal import Decimal

import allure
import pytest

from ui_tests.pages.dashboard_page import DashboardPage
from ui_tests.test_data import (
    DISPLAY_STEP,
    HIGH_GLUCOSE_VALUE,
    HIGH_NOTIFICATION_THRESHOLD,
    LOW_GLUCOSE_VALUE,
    LOW_NOTIFICATION_THRESHOLD,
    NORMAL_GLUCOSE_VALUE,
)


@allure.title("Глюкоза и подпись на Dashboard ({param_id})")
@pytest.mark.parametrize(
    ("glucose_value", "glucose_label"),
    [
        pytest.param(LOW_GLUCOSE_VALUE, "Низкий", id="low"),
        pytest.param(NORMAL_GLUCOSE_VALUE, "Норма", id="normal"),
        pytest.param(HIGH_GLUCOSE_VALUE, "Высокий", id="high"),
        pytest.param(LOW_NOTIFICATION_THRESHOLD - DISPLAY_STEP, "Низкий", id="below-low"),
        pytest.param(LOW_NOTIFICATION_THRESHOLD, "Низкий", id="at-low"),
        pytest.param(LOW_NOTIFICATION_THRESHOLD + DISPLAY_STEP, "Норма", id="above-low"),
        pytest.param(HIGH_NOTIFICATION_THRESHOLD - DISPLAY_STEP, "Норма", id="below-high"),
        pytest.param(HIGH_NOTIFICATION_THRESHOLD, "Высокий", id="at-high"),
        pytest.param(HIGH_NOTIFICATION_THRESHOLD + DISPLAY_STEP, "Высокий", id="above-high"),
    ],
)
def test_dashboard_displays_glucose(
    dashboard: DashboardPage, glucose_value: Decimal, glucose_label: str
):
    dashboard.send_glucose(glucose_value)

    dashboard.expect_glucose(glucose_value, glucose_label)


@allure.title("Devpanel отклоняет пустое измерение")
def test_dashboard_rejects_empty_glucose(dashboard: DashboardPage):
    dashboard.submit_empty_glucose()

    dashboard.expect_empty_submission_rejected()
