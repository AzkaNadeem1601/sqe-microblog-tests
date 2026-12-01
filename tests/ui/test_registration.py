"""UI: new-user registration workflow."""
import pytest

from framework.data_factory import unique_name
from pages import LoginPage, RegisterPage


@pytest.fixture
def register_page(page):
    return page(RegisterPage).open()


@pytest.mark.smoke
def test_successful_registration_redirects_to_login(register_page):
    name = unique_name("reg")
    login_page = register_page.register(name, f"{name}@example.com", "S3cret!")
    assert "Congratulations, you are now a registered user!" in login_page.flash_messages()
    assert login_page.heading == "Sign In"


def test_registered_user_can_log_in(register_page):
    name = unique_name("reg")
    login_page = register_page.register(name, f"{name}@example.com", "S3cret!")
    home = login_page.login(name, "S3cret!")
    assert home.heading == f"Hi, {name}!"


def test_register_link_from_login_page(page):
    register = page(LoginPage).open().go_to_register()
    assert register.heading == "Register"


def test_duplicate_username_is_rejected(register_page, user):
    register_page.register_expecting_errors(user.username, "brand-new@example.com", "pw")
    assert "Please use a different username." in register_page.field_errors()


def test_duplicate_email_is_rejected(register_page, user):
    register_page.register_expecting_errors(unique_name(), user.email, "pw")
    assert "Please use a different email address." in register_page.field_errors()


@pytest.mark.parametrize("bad_email", ["not-an-email", "missing@tld", "@example.com"])
def test_invalid_email_is_rejected(register_page, bad_email):
    register_page.register_expecting_errors(unique_name(), bad_email, "pw")
    assert "Invalid email address." in register_page.field_errors()


def test_mismatched_passwords_are_rejected(register_page):
    name = unique_name()
    register_page.register_expecting_errors(name, f"{name}@example.com", "one", "two")
    assert "Field must be equal to password." in register_page.field_errors()


@pytest.mark.parametrize("empty_field", ["username", "email", "password", "password2"])
def test_required_fields_are_enforced_by_the_browser(register_page, empty_field):
    name = unique_name()
    values = {"username": name, "email": f"{name}@example.com",
              "password": "pw", "password2": "pw", empty_field: ""}
    register_page.fill(**values).submit()
    # HTML5 'required' blocks the submit: we stay on the page and the browser
    # reports a validation message on the empty field.
    assert register_page.current_path.startswith(RegisterPage.PATH)
    assert register_page.validation_message(RegisterPage.FIELDS[empty_field]) != ""
