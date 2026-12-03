from decimal import Decimal
from urllib.parse import urlsplit

import allure
from playwright.sync_api import Page, Response, expect


DASHBOARD_URL = "https://ips.alexgallax-edu.ru/dashboard"
NO_GLUCOSE_READING = "--"


class DashboardPage:
    def __init__(self, page: Page, pump_id: str):
        self._page = page
        self._pump_id = pump_id

        main = page.get_by_role("main")
        glucose_card = main.get_by_role("region", name="Текущий уровень глюкозы", exact=True)
        self._glucose_value = glucose_card.locator(".glucose-value")
        self._glucose_label = glucose_card.locator(".glucose-level-label")
        self._pump_input = main.get_by_placeholder("например, student_ivanov", exact=True)
        self._apply = main.get_by_role("button", name="Применить", exact=True)

        sidebar = page.get_by_role("complementary")
        self._telemetry_input = sidebar.get_by_role(
            "textbox", name="Значение глюкозы", exact=True
        )
        self._send = sidebar.get_by_role("button", name="Отправить", exact=True)
        self._invalid_glucose_message = sidebar.get_by_text(
            "Введите корректное число", exact=True
        )
        self._alerts_count = (
            sidebar.get_by_role("navigation").get_by_role("link", name="Тревоги").locator("#alarms")
        )

    @allure.step("Открыть Dashboard")
    def open(self) -> None:
        response = self._page.goto(DASHBOARD_URL, wait_until="domcontentloaded")
        if response is None or not response.ok:
            raise RuntimeError("Не удалось открыть Dashboard")

    def select_new_pump(self) -> None:
        with allure.step(f"Выбрать тестовую помпу {self._pump_id}"):
            self._pump_input.fill(self._pump_id)
            self._apply.click()
            expect(self._apply, "Выбор помпы не применился").to_be_disabled()
            # Перечитываем страницу, чтобы старый опрос не подставил чужой счётчик.
            self._page.reload(wait_until="domcontentloaded")
            expect(self._pump_input, "Выбранный ID не сохранился").to_have_value(self._pump_id)
            expect(self._glucose_value, "Статус новой помпы не готов").to_have_text(
                NO_GLUCOSE_READING
            )

    @allure.step("Отправить через Devpanel глюкозу {glucose_value}")
    def send_glucose(self, glucose_value: Decimal) -> None:
        self._telemetry_input.fill(str(glucose_value))
        telemetry_path = f"/api/v1/pumps/{self._pump_id}/telemetry"

        def is_pump_telemetry(response: Response) -> bool:
            return (
                urlsplit(response.url).path == telemetry_path
                and response.request.method == "POST"
            )

        with self._page.expect_response(is_pump_telemetry) as sent:
            self._send.click()
        if not sent.value.ok:
            raise RuntimeError(f"Devpanel не отправил измерение. HTTP {sent.value.status}")

    @allure.step("Попробовать отправить пустое значение")
    def submit_empty_glucose(self) -> None:
        self._telemetry_input.fill("")
        self._send.click()

    @allure.step("Проверить ошибку ввода и отсутствие измерения")
    def expect_empty_submission_rejected(self) -> None:
        expect(
            self._invalid_glucose_message, "Devpanel должен сообщить об ошибке"
        ).to_be_visible()
        expect(self._glucose_value, "Пустой ввод изменил глюкозу").to_have_text(
            NO_GLUCOSE_READING
        )

    @allure.step("Проверить глюкозу {glucose_value} и подпись {glucose_label}")
    def expect_glucose(self, glucose_value: Decimal, glucose_label: str) -> None:
        display_value = f"{glucose_value:.1f}"
        expect(
            self._glucose_value, f"В карточке должна появиться глюкоза {display_value}"
        ).to_have_text(display_value)
        expect(
            self._glucose_label, f"Для {display_value} ожидается подпись «{glucose_label}»"
        ).to_have_text(glucose_label)

    @allure.step("Прочитать счётчик тревог")
    def read_alerts_count(self) -> int:
        if self._alerts_count.count() == 0:
            return 0
        return int(self._alerts_count.inner_text().strip())

    @allure.step("Дождаться счётчика тревог {expected_alerts_count}")
    def expect_alerts_count(self, expected_alerts_count: int) -> None:
        expect(
            self._alerts_count,
            f"У пункта «Тревоги» должно отображаться число {expected_alerts_count}",
        ).to_have_text(str(expected_alerts_count))
        expect(self._alerts_count).to_be_visible()
