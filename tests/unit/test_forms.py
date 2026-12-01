"""Unit tests for WTForms validation rules (registration, posts, profile)."""
import pytest
from werkzeug.datastructures import MultiDict

from app.auth.forms import LoginForm, RegistrationForm, ResetPasswordForm
from app.main.forms import EditProfileForm, MessageForm, PostForm

pytestmark = pytest.mark.unit

VALID_REGISTRATION = {"username": "newbie", "email": "newbie@example.com",
                      "password": "secret", "password2": "secret"}


def registration(**overrides):
    data = {**VALID_REGISTRATION, **overrides}
    return RegistrationForm(formdata=MultiDict(data))


class TestRegistrationForm:
    def test_valid_data_passes(self, request_ctx):
        assert registration().validate()

    def test_duplicate_username_rejected(self, request_ctx, make_user):
        make_user(username="taken")
        form = registration(username="taken")
        assert not form.validate()
        assert "Please use a different username." in form.username.errors

    def test_duplicate_email_rejected(self, request_ctx, make_user):
        make_user(email="taken@example.com")
        form = registration(email="taken@example.com")
        assert not form.validate()
        assert "Please use a different email address." in form.email.errors

    @pytest.mark.parametrize("email", ["plainaddress", "no-at.example.com",
                                       "@example.com", "user@", "a b@example.com"])
    def test_invalid_email_rejected(self, request_ctx, email):
        form = registration(email=email)
        assert not form.validate()
        assert form.email.errors

    def test_mismatched_passwords_rejected(self, request_ctx):
        form = registration(password2="different")
        assert not form.validate()
        assert "Field must be equal to password." in form.password2.errors

    @pytest.mark.parametrize("field", ["username", "email", "password", "password2"])
    def test_each_field_is_required(self, request_ctx, field):
        form = registration(**{field: ""})
        assert not form.validate()
        assert "This field is required." in getattr(form, field).errors


class TestLoginAndResetForms:
    def test_login_requires_username_and_password(self, request_ctx):
        form = LoginForm(formdata=MultiDict({}))
        assert not form.validate()
        assert form.username.errors and form.password.errors

    def test_login_remember_me_is_optional(self, request_ctx):
        form = LoginForm(formdata=MultiDict({"username": "a", "password": "b"}))
        assert form.validate()

    def test_reset_password_requires_matching_passwords(self, request_ctx):
        form = ResetPasswordForm(formdata=MultiDict(
            {"password": "one", "password2": "two"}))
        assert not form.validate()


class TestPostAndMessageLength:
    """Boundary-value analysis on the 1..140 character limit."""

    @pytest.mark.parametrize("length,valid", [
        (0, False),     # below minimum
        (1, True),      # minimum
        (2, True),
        (139, True),
        (140, True),    # maximum
        (141, False),   # just above maximum
        (500, False),
    ])
    @pytest.mark.parametrize("form_cls,field", [(PostForm, "post"),
                                                (MessageForm, "message")])
    def test_length_boundaries(self, request_ctx, form_cls, field, length, valid):
        form = form_cls(formdata=MultiDict({field: "x" * length}))
        assert form.validate() is valid

    def test_whitespace_only_post_is_rejected(self, request_ctx):
        assert not PostForm(formdata=MultiDict({"post": "   "})).validate()


class TestEditProfileForm:
    def make(self, original, **data):
        return EditProfileForm(original, formdata=MultiDict(data))

    def test_keeping_own_username_is_allowed(self, request_ctx, make_user):
        make_user(username="me")
        assert self.make("me", username="me", about_me="").validate()

    def test_changing_to_taken_username_rejected(self, request_ctx, make_user):
        make_user(username="me")
        make_user(username="other")
        form = self.make("me", username="other")
        assert not form.validate()
        assert "Please use a different username." in form.username.errors

    def test_changing_to_free_username_allowed(self, request_ctx, make_user):
        make_user(username="me")
        assert self.make("me", username="brand-new").validate()

    @pytest.mark.parametrize("length,valid", [(0, True), (140, True), (141, False)])
    def test_about_me_length_boundaries(self, request_ctx, length, valid):
        form = self.make("me", username="me", about_me="a" * length)
        assert form.validate() is valid

    def test_username_required(self, request_ctx):
        assert not self.make("me", username="").validate()
