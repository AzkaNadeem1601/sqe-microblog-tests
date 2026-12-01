"""Fixtures for Selenium UI tests: live server, browser, page objects, test data."""
import os
import re

import pytest

from app import create_app, db
from framework.app_config import live_server_config
from framework.data_factory import Seeder, UserData
from framework.driver_factory import create_driver
from framework.live_server import LiveServer
from framework.settings import Settings
from pages import LoginPage


def pytest_collection_modifyitems(items):
    """Every test under tests/ui gets the `ui` marker automatically."""
    for item in items:
        if "tests/ui/" in item.nodeid.replace("\\", "/"):
            item.add_marker(pytest.mark.ui)


# ---------------------------------------------------------------- session-wide
@pytest.fixture(scope="session")
def settings(pytestconfig) -> Settings:
    return Settings.from_pytest_config(pytestconfig)


@pytest.fixture(scope="session")
def live_app(tmp_path_factory):
    """The Microblog app backed by a temporary SQLite file."""
    db_file = tmp_path_factory.mktemp("db") / "ui_tests.db"
    flask_app = create_app(live_server_config(str(db_file)))
    with flask_app.app_context():
        db.create_all()
    return flask_app


@pytest.fixture(scope="session")
def live_server(live_app):
    server = LiveServer(live_app).start()
    yield server
    server.stop()


@pytest.fixture(scope="session")
def base_url(live_server) -> str:
    return live_server.url


@pytest.fixture(scope="session")
def seed(live_app) -> Seeder:
    """Create users/posts/follows directly in the DB (fast test set-up)."""
    return Seeder(live_app)


# ---------------------------------------------------------------- per test
@pytest.fixture
def driver(request, settings):
    """A fresh browser per test (clean cookies = isolated tests).
    Saves a screenshot if the test fails."""
    web_driver = create_driver(settings)
    yield web_driver
    report = getattr(request.node, "rep_call", None)
    if report is not None and report.failed:
        os.makedirs(settings.screenshot_dir, exist_ok=True)
        name = re.sub(r"[^\w.-]+", "_", request.node.nodeid)[-150:]
        web_driver.save_screenshot(os.path.join(settings.screenshot_dir, f"{name}.png"))
    web_driver.quit()


@pytest.fixture
def page(driver, base_url, settings):
    """Factory for page objects: ``page(LoginPage).open()``."""
    def _make(page_cls):
        return page_cls(driver, base_url, settings.timeout)
    return _make


@pytest.fixture
def user(seed) -> UserData:
    """A brand-new registered user (not logged in)."""
    return seed.user()


@pytest.fixture
def logged_in(page, user):
    """Log ``user`` in through the UI and return the HomePage."""
    return page(LoginPage).open().login(user.username, user.password)
