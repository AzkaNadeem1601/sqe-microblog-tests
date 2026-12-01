"""Test configurations for the Microblog application.

They extend the app's own ``Config`` class and switch off the external
services (Elasticsearch, e-mail, translation) that are out of scope.
"""
from config import Config  # microblog/config.py


class UnitTestConfig(Config):
    TESTING = True
    SECRET_KEY = "unit-test-secret-key-at-least-32-bytes"
    SQLALCHEMY_DATABASE_URI = "sqlite://"   # in-memory, fresh per test
    WTF_CSRF_ENABLED = False                 # lets the test client post forms
    ELASTICSEARCH_URL = None
    MS_TRANSLATOR_KEY = None
    MAIL_SERVER = None
    MAIL_SUPPRESS_SEND = True
    SERVER_NAME = "localhost.test"           # url_for() outside a request
    POSTS_PER_PAGE = 25


def live_server_config(database_path: str):
    """Config for the real server that Selenium talks to (CSRF stays ON)."""

    class LiveServerConfig(Config):
        TESTING = True
        SECRET_KEY = "ui-test-secret-key-at-least-32-bytes!"
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{database_path}"
        ELASTICSEARCH_URL = None
        MS_TRANSLATOR_KEY = None
        MAIL_SERVER = None
        MAIL_SUPPRESS_SEND = True
        LOG_TO_STDOUT = True
        POSTS_PER_PAGE = 25

    return LiveServerConfig
