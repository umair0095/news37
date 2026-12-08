import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from . import config
from .support import App


def pytest_sessionstart(session):
    if "CHANGE-ME" in config.BASE_URL:
        pytest.exit(
            "Set LIVE_URL in e2e/config.py or export E2E_BASE_URL=<site url>", returncode=2
        )


@pytest.fixture(scope="session")
def driver():
    opts = Options()
    if config.HEADLESS:
        opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1366,900")
    drv = webdriver.Chrome(options=opts)
    yield drv
    drv.quit()


@pytest.fixture()
def app(driver):
    driver.get(config.BASE_URL)
    driver.delete_all_cookies()
    driver.execute_script("window.localStorage.clear(); window.sessionStorage.clear();")
    return App(driver)


@pytest.fixture()
def logged_in(app):
    app.login(config.TEST_USERNAME, config.TEST_PASSWORD)
    return app
