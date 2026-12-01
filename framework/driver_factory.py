"""Creates Selenium WebDriver instances.

Adding a new browser = adding one small builder function and one entry in
``_BUILDERS``. Tests never create drivers themselves.
"""
from selenium import webdriver
from selenium.webdriver.remote.webdriver import WebDriver

from framework.settings import Settings

# Force English so assertions on visible text are stable (the app also ships
# a Spanish translation and picks the language from the Accept-Language header).
_LANG = "en-US"


def _chrome(settings: Settings) -> WebDriver:
    options = webdriver.ChromeOptions()
    if settings.headless:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument(f"--lang={_LANG}")
    options.add_argument(
        f"--window-size={settings.window_width},{settings.window_height}")
    options.add_experimental_option(
        "prefs", {"intl.accept_languages": "en-US,en"})
    service = webdriver.ChromeService(executable_path=settings.driver_path) \
        if settings.driver_path else webdriver.ChromeService()
    return webdriver.Chrome(options=options, service=service)


def _firefox(settings: Settings) -> WebDriver:
    options = webdriver.FirefoxOptions()
    if settings.headless:
        options.add_argument("-headless")
    options.set_preference("intl.accept_languages", "en-US, en")
    service = webdriver.FirefoxService(executable_path=settings.driver_path) \
        if settings.driver_path else webdriver.FirefoxService()
    driver = webdriver.Firefox(options=options, service=service)
    driver.set_window_size(settings.window_width, settings.window_height)
    return driver


def _edge(settings: Settings) -> WebDriver:
    options = webdriver.EdgeOptions()
    if settings.headless:
        options.add_argument("--headless=new")
    options.add_argument(f"--lang={_LANG}")
    options.add_argument(
        f"--window-size={settings.window_width},{settings.window_height}")
    return webdriver.Edge(options=options)


_BUILDERS = {"chrome": _chrome, "firefox": _firefox, "edge": _edge}


def create_driver(settings: Settings) -> WebDriver:
    try:
        builder = _BUILDERS[settings.browser]
    except KeyError:
        raise ValueError(
            f"Unsupported browser '{settings.browser}'. "
            f"Choose one of: {', '.join(_BUILDERS)}") from None
    driver = builder(settings)
    driver.set_page_load_timeout(30)
    return driver
