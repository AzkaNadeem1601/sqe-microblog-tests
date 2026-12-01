"""Central place for run-time settings.

Every value can be set from the command line (see the root ``conftest.py``)
or from an environment variable, so CI and local runs use the same code.
"""
import os
from dataclasses import dataclass


def _env_bool(name: str, default: bool) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    browser: str = "chrome"          # chrome | firefox | edge
    headless: bool = True
    timeout: int = 10                 # seconds for explicit waits
    window_width: int = 1366          # wide enough that the navbar is not collapsed
    window_height: int = 900
    driver_path: str | None = None    # optional explicit driver binary
    screenshot_dir: str = "reports/screenshots"

    @classmethod
    def from_pytest_config(cls, config) -> "Settings":
        def opt(name, env, default):
            value = config.getoption(name, default=None)
            if value is None:
                value = os.environ.get(env, default)
            return value

        headless_opt = config.getoption("--headed", default=False)
        headless = False if headless_opt else _env_bool("HEADLESS", True)
        return cls(
            browser=str(opt("--browser", "BROWSER", "chrome")).lower(),
            headless=headless,
            timeout=int(opt("--ui-timeout", "UI_TIMEOUT", 10)),
            driver_path=os.environ.get("CHROMEDRIVER_PATH")
            or os.environ.get("WEBDRIVER_PATH"),
        )
