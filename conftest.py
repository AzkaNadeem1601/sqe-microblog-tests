"""Root conftest: command-line options and reporting hooks used by all tests."""
import pytest


def pytest_addoption(parser):
    group = parser.getgroup("ui", "Selenium UI test options")
    group.addoption("--browser", action="store", default=None,
                    choices=["chrome", "firefox", "edge"],
                    help="Browser for UI tests (default: chrome, or $BROWSER)")
    group.addoption("--headed", action="store_true", default=False,
                    help="Show the browser window instead of running headless")
    group.addoption("--ui-timeout", action="store", default=None, type=int,
                    help="Explicit-wait timeout in seconds (default: 10)")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Store each phase's report on the test item so fixtures can see
    whether the test failed (used to take screenshots on failure)."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)
