import allure
import pytest

from ui_tests.pages.dashboard_page import DashboardPage
from ui_tests.test_data import (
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
        pytest.param("4.4", "Низкий", id="below-low"),
        pytest.param(LOW_NOTIFICATION_THRESHOLD, "Низкий", id="at-low"),
        pytest.param("4.6", "Норма", id="above-low"),
        pytest.param("9.9", "Норма", id="below-high"),
        pytest.param(HIGH_NOTIFICATION_THRESHOLD, "Высокий", id="at-high"),
        pytest.param("10.1", "Высокий", id="above-high"),
    ],
)
def test_dashboard_displays_glucose(
    dashboard: DashboardPage, glucose_value: str, glucose_label: str
):
    dashboard.send_glucose(glucose_value)

    dashboard.expect_glucose(glucose_value, glucose_label)


@allure.title("Devpanel отклоняет пустое измерение")
def test_dashboard_rejects_empty_glucose(dashboard: DashboardPage):
    dashboard.send_glucose("")

    dashboard.expect_empty_submission_rejected()
