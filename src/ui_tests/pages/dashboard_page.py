import allure
from playwright.sync_api import Page, expect


DASHBOARD_URL = "https://ips.alexgallax-edu.ru/dashboard"
NO_GLUCOSE_READING = "--"


class DashboardPage:
    def __init__(self, page: Page):
        self._page = page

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

    @allure.step("Открыть Dashboard для помпы {pump_id}")
    def open_for_pump(self, pump_id: str) -> None:
        response = self._page.goto(DASHBOARD_URL, wait_until="domcontentloaded")
        if response is None or not response.ok:
            raise RuntimeError("Не удалось открыть Dashboard")

        self._pump_input.fill(pump_id)
        self._apply.click()
        expect(self._apply, "Выбор помпы не применился").to_be_disabled()
        # После перезагрузки старые запросы уже не обновят счётчик.
        self._page.reload(wait_until="domcontentloaded")
        expect(self._pump_input, "Выбранный ID не сохранился").to_have_value(pump_id)
        expect(self._glucose_value, "Статус новой помпы не готов").to_have_text(NO_GLUCOSE_READING)

    @allure.step("Отправить значение «{glucose_value}» через Devpanel")
    def send_glucose(self, glucose_value: str) -> None:
        self._telemetry_input.fill(glucose_value)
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
    def expect_glucose(self, glucose_value: str, glucose_label: str) -> None:
        expect(
            self._glucose_value, f"В карточке должна появиться глюкоза {glucose_value}"
        ).to_have_text(glucose_value)
        expect(
            self._glucose_label, f"Для {glucose_value} ожидается подпись «{glucose_label}»"
        ).to_have_text(glucose_label)

    @allure.step("Прочитать счётчик тревог")
    def read_alerts_count(self) -> int:
        if self._alerts_count.count() == 0:
            return 0
        return int(self._alerts_count.inner_text())

    @allure.step("Дождаться счётчика тревог {expected_alerts_count}")
    def expect_alerts_count(self, expected_alerts_count: int) -> None:
        expect(
            self._alerts_count,
            f"У пункта «Тревоги» должно отображаться число {expected_alerts_count}",
        ).to_have_text(str(expected_alerts_count))
        expect(self._alerts_count).to_be_visible()
