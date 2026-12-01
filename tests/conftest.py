"""Fixtures shared by unit and integration tests (no browser)."""
import pytest

from app import create_app, db as _db
from framework import data_factory
from framework.app_config import UnitTestConfig


@pytest.fixture
def app():
    """A fresh Microblog app with an empty in-memory database per test."""
    flask_app = create_app(UnitTestConfig)
    with flask_app.app_context():
        _db.create_all()
        yield flask_app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def db(app):
    return _db


@pytest.fixture
def request_ctx(app):
    """Request context for code that calls url_for()/request (forms, to_dict)."""
    with app.test_request_context():
        yield


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def make_user(app):
    """Factory fixture: ``make_user(username=..., password=...)``."""
    return data_factory.create_user


@pytest.fixture
def make_posts(app):
    return data_factory.create_posts
