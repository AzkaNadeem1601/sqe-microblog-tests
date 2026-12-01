"""UI: login, logout, access control and password-reset request."""
import pytest

from pages import HomePage, LoginPage, ResetPasswordRequestPage

INVALID = "Invalid username or password"


@pytest.fixture
def login_page(page):
    return page(LoginPage).open()


@pytest.mark.smoke
def test_valid_login_shows_personal_home_page(login_page, user):
    home = login_page.login(user.username, user.password)
    assert home.heading == f"Hi, {user.username}!"
    assert home.navbar.is_logged_in()


@pytest.mark.smoke
def test_login_page_title(login_page):
    assert login_page.title == "Sign In - Microblog"


@pytest.mark.parametrize("scenario", ["wrong_password", "unknown_user",
                                      "wrong_case_username", "password_case"])
def test_invalid_credentials_are_rejected(login_page, user, scenario):
    username, password = {
        "wrong_password": (user.username, "wrong-password"),
        "unknown_user": ("no-such-user", user.password),
        "wrong_case_username": (user.username.upper(), user.password),
        "password_case": (user.username, user.password.swapcase()),
    }[scenario]
    login_page.login_expecting_failure(username, password)
    assert INVALID in login_page.flash_messages()
    assert not login_page.navbar.is_logged_in()


def test_logout_returns_to_anonymous_state(logged_in):
    login_page = logged_in.navbar.logout()
    assert not login_page.navbar.is_logged_in()
    assert "Login" in login_page.navbar.visible_links()


def test_protected_page_requires_login(page):
    login_page = page(LoginPage)
    login_page.driver.get(login_page.base_url + "/explore")
    login_page.wait_until_loaded()
    assert "Please log in to access this page." in login_page.flash_messages()
    assert "next=" in login_page.current_path


def test_login_redirects_back_to_requested_page(page, user):
    login_page = page(LoginPage)
    login_page.driver.get(login_page.base_url + "/edit_profile")
    login_page.wait_until_loaded()
    login_page.fill(user.username, user.password).submit()
    login_page.wait_for_path("/edit_profile")
    assert login_page.current_path == "/edit_profile"


def test_logged_in_user_visiting_login_is_sent_home(logged_in, page):
    page(LoginPage).driver.get(logged_in.base_url + LoginPage.PATH)
    assert page(HomePage).wait_until_loaded().heading.startswith("Hi,")


@pytest.mark.parametrize("email_kind", ["registered", "unknown"])
def test_password_reset_request_shows_same_message(login_page, user, email_kind):
    """The app must not reveal whether an e-mail address is registered."""
    email = user.email if email_kind == "registered" else "nobody@example.com"
    reset_page = login_page.go_to_reset_password()
    assert isinstance(reset_page, ResetPasswordRequestPage)
    back_on_login = reset_page.request_reset(email)
    assert ("Check your email for the instructions to reset your password"
            in back_on_login.flash_messages())
