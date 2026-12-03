import os
from collections.abc import Iterator
from contextlib import suppress
from uuid import uuid4

import allure
import pytest
from playwright.sync_api import Browser, BrowserContext, Error, Page, expect, sync_playwright

from ui_tests.pages.dashboard_page import DashboardPage
from ui_tests.test_data import LOW_NOTIFICATION_THRESHOLD


UI_TIMEOUT_MS = 12_000
NAVIGATION_TIMEOUT_MS = 25_000
expect.set_options(timeout=UI_TIMEOUT_MS)


@pytest.fixture(scope="session")
def browser() -> Iterator[Browser]:
    proxy_server = os.getenv("IPS_TEST_PROXY")
    with sync_playwright() as playwright:
        chromium = playwright.chromium.launch(
            headless=True,
            executable_path=os.getenv("IPS_CHROMIUM_EXECUTABLE"),
            proxy={"server": proxy_server} if proxy_server else None,
        )
        try:
            yield chromium
        finally:
            chromium.close()


@pytest.fixture
def context(browser: Browser) -> Iterator[BrowserContext]:
    browser_context = browser.new_context()
    try:
        yield browser_context
    finally:
        browser_context.close()


@pytest.fixture
def page(context: BrowserContext) -> Iterator[Page]:
    test_page = context.new_page()
    test_page.set_default_timeout(UI_TIMEOUT_MS)
    test_page.set_default_navigation_timeout(NAVIGATION_TIMEOUT_MS)
    try:
        yield test_page
    finally:
        test_page.close()


@pytest.fixture
def test_pump_id() -> str:
    return f"ui-tests-{uuid4().hex}"


@pytest.fixture
def dashboard(page: Page, test_pump_id: str) -> DashboardPage:
    dashboard_page = DashboardPage(page, test_pump_id)
    dashboard_page.open()
    dashboard_page.select_new_pump()
    return dashboard_page


@pytest.fixture
def dashboard_with_existing_alert(dashboard: DashboardPage) -> DashboardPage:
    initial_alerts_count = dashboard.read_alerts_count()
    dashboard.send_glucose(LOW_NOTIFICATION_THRESHOLD)
    dashboard.expect_alerts_count(initial_alerts_count + 1)
    return dashboard


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    result = yield
    report = result.get_result()
    browser_page = item.funcargs.get("page")
    if report.when == "call" and report.failed and browser_page and not browser_page.is_closed():
        with suppress(Error):
            allure.attach(
                browser_page.screenshot(timeout=2_000),
                name="Dashboard при падении теста",
                attachment_type=allure.attachment_type.PNG,
            )
