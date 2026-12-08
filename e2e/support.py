import time
from typing import Callable

from selenium.common.exceptions import ElementClickInterceptedException, StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from . import config

Locator = tuple[str, str]


def tid(name: str) -> Locator:
    return (By.CSS_SELECTOR, f'[data-testid="{name}"], #{name}')


class App:
    def __init__(self, driver: WebDriver) -> None:
        self.driver = driver
        self.wait = WebDriverWait(
            driver, config.TIMEOUT, ignored_exceptions=(StaleElementReferenceException,)
        )

    def pause(self) -> None:
        if config.DEMO_MODE:
            time.sleep(config.DEMO_DELAY)

    def url(self, path: str = "/") -> str:
        prefix = "/#" if config.HASH_ROUTING else ""
        return f"{config.BASE_URL}{prefix}{path}"

    def open(self, path: str = "/") -> None:
        self.driver.get(self.url(path))
        self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "#main-content")))
        self.pause()

    def go(self, path: str) -> None:
        self.open(path)

    def visible(self, name: str) -> WebElement:
        return self.wait.until(EC.visibility_of_element_located(tid(name)))

    def gone(self, name: str) -> None:
        self.wait.until(EC.invisibility_of_element_located(tid(name)))

    def exists(self, name: str) -> bool:
        return bool(self.driver.find_elements(*tid(name)))

    def text_of(self, name: str) -> str:
        return self.visible(name).text

    def wait_text(self, name: str, expected: str) -> None:
        self.wait.until(EC.text_to_be_present_in_element(tid(name), expected))

    def wait_value(self, name: str, expected: str) -> None:
        self.wait.until(EC.text_to_be_present_in_element_value(tid(name), expected))

    def wait_path(self, fragment: str) -> None:
        self.wait.until(EC.url_contains(fragment))

    def press(self, find: Callable[[], WebElement]) -> None:
        def attempt(_driver: WebDriver) -> bool:
            element = find()
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'instant'});", element)
            try:
                element.click()
            except ElementClickInterceptedException:
                return False
            return True

        self.wait.until(attempt)
        self.pause()

    def press_locator(self, locator: Locator) -> None:
        self.press(lambda: self.wait.until(EC.element_to_be_clickable(locator)))

    def click(self, name: str) -> None:
        self.press_locator(tid(name))

    def type(self, name: str, text: str) -> None:
        el = self.wait.until(EC.element_to_be_clickable(tid(name)))
        el.clear()
        el.send_keys(text)
        self.pause()

    def set_date(self, name: str, iso: str) -> None:
        el = self.visible(name)
        self.driver.execute_script(
            """
            const el = arguments[0];
            const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
            setter.call(el, arguments[1]);
            el.dispatchEvent(new Event('input', {bubbles: true}));
            el.dispatchEvent(new Event('change', {bubbles: true}));
            """,
            el,
            iso,
        )
        self.pause()

    def login(self, username: str, password: str) -> None:
        self.go("/login")
        self.type("login-username", username)
        self.type("login-password", password)
        self.click("login-submit")
        self.visible("nav-logout")

    def logout(self) -> None:
        self.click("nav-logout")
        self.visible("nav-login")

    def first(self, name: str) -> WebElement:
        self.wait.until(lambda d: any(e.is_displayed() for e in d.find_elements(*tid(name))))
        return next(e for e in self.driver.find_elements(*tid(name)) if e.is_displayed())

    def click_first(self, name: str) -> None:
        self.press(lambda: self.first(name))

    def wait_attr(self, name: str, attr: str, value: str) -> None:
        self.wait.until(lambda d: d.find_element(*tid(name)).get_attribute(attr) == value)

    def xpath_visible(self, xpath: str) -> WebElement:
        return self.wait.until(EC.visibility_of_element_located((By.XPATH, xpath)))

    def xpath_click(self, xpath: str) -> None:
        self.press_locator((By.XPATH, xpath))

    def css_all(self, selector: str) -> list[WebElement]:
        return self.driver.find_elements(By.CSS_SELECTOR, selector)

    def css_visible(self, selector: str) -> WebElement:
        return self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, selector)))

    def css_gone(self, selector: str) -> None:
        self.wait.until(lambda d: not d.find_elements(By.CSS_SELECTOR, selector))

    def css_click(self, selector: str) -> None:
        self.press_locator((By.CSS_SELECTOR, selector))

    def css_attr(self, selector: str, attr: str, value: str) -> None:
        self.wait.until(
            lambda d: (els := d.find_elements(By.CSS_SELECTOR, selector))
            and els[0].get_attribute(attr) == value
        )

    def xpath_type(self, xpath: str, text: str) -> None:
        el = self.wait.until(EC.element_to_be_clickable((By.XPATH, xpath)))
        el.clear()
        el.send_keys(text)
        self.pause()
