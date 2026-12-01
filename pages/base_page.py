"""BasePage: shared waits and helpers every page object inherits."""
from selenium.common.exceptions import (ElementClickInterceptedException,
                                        TimeoutException)
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

Locator = tuple[str, str]


class BasePage:
    #: URL path of the page, relative to the base URL. Subclasses override.
    PATH = "/"

    # Locators common to every page (base.html layout)
    HEADING = (By.TAG_NAME, "h1")
    FLASH_MESSAGES = (By.CSS_SELECTOR, ".alert.alert-info")
    FIELD_ERRORS = (By.CSS_SELECTOR, ".invalid-feedback")

    def __init__(self, driver: WebDriver, base_url: str, timeout: int = 10):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)

    # ---------- navigation ----------
    def open(self, **path_params):
        self.driver.get(self.base_url + self.PATH.format(**path_params))
        return self.wait_until_loaded()

    def wait_until_loaded(self):
        """Override to wait for a page-specific element."""
        self.wait.until(EC.presence_of_element_located(self.HEADING))
        return self

    @property
    def current_path(self) -> str:
        url = self.driver.current_url
        return url[len(self.base_url):] if url.startswith(self.base_url) else url

    def wait_for_path(self, fragment: str) -> None:
        self.wait.until(EC.url_contains(fragment))

    # ---------- element helpers (explicit waits everywhere) ----------
    def find(self, locator: Locator) -> WebElement:
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator: Locator) -> list[WebElement]:
        return self.driver.find_elements(*locator)

    def click(self, locator: Locator) -> None:
        """Click an element once it is clickable.

        The element is scrolled to the middle of the window first. On long
        pages (e.g. 25 posts) the default scroll can leave a link outside the
        visible area, which raises ElementClickInterceptedException.
        """
        element = self.wait.until(EC.element_to_be_clickable(locator))
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", element)
        try:
            element.click()
        except ElementClickInterceptedException:
            self.driver.execute_script("arguments[0].click();", element)

    def type(self, locator: Locator, text: str, clear: bool = True) -> None:
        element = self.find(locator)
        if clear:
            element.clear()
        element.send_keys(text)

    def value_of(self, locator: Locator) -> str:
        return self.find(locator).get_attribute("value") or ""

    def text_of(self, locator: Locator) -> str:
        return self.find(locator).text.strip()

    def is_present(self, locator: Locator, timeout: float = 0) -> bool:
        if timeout == 0:
            return len(self.driver.find_elements(*locator)) > 0
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def remove_attribute(self, locator: Locator, attribute: str) -> None:
        """Used by negative tests to bypass client-side (HTML5) validation."""
        self.driver.execute_script(
            "arguments[0].removeAttribute(arguments[1]);",
            self.find(locator), attribute)

    def validation_message(self, locator: Locator) -> str:
        """The browser's HTML5 validation message for an input ('' if valid)."""
        return self.driver.execute_script(
            "return arguments[0].validationMessage;", self.find(locator))

    # ---------- things every page shows ----------
    @property
    def heading(self) -> str:
        return self.text_of(self.HEADING)

    @property
    def title(self) -> str:
        return self.driver.title

    def flash_messages(self) -> list[str]:
        return [e.text.strip() for e in self.find_all(self.FLASH_MESSAGES)]

    def field_errors(self) -> list[str]:
        # textContent works whether or not Bootstrap's CSS has loaded
        return [e.get_attribute("textContent").strip()
                for e in self.find_all(self.FIELD_ERRORS)]

    @property
    def navbar(self):
        from pages.components import NavBar
        return NavBar(self.driver, self.base_url, self.timeout)
