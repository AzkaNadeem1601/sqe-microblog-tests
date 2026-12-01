"""Unit tests for password-reset JWTs and API bearer tokens."""
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.models import User

pytestmark = pytest.mark.unit


class TestResetPasswordToken:
    def test_valid_token_returns_the_user(self, make_user):
        user = make_user()
        token = user.get_reset_password_token()
        assert User.verify_reset_password_token(token) == user

    def test_expired_token_is_rejected(self, make_user):
        token = make_user().get_reset_password_token(expires_in=-1)
        assert User.verify_reset_password_token(token) is None

    def test_token_signed_with_other_secret_is_rejected(self, make_user):
        user = make_user()
        forged = jwt.encode({"reset_password": user.id,
                             "exp": datetime.now(timezone.utc) + timedelta(minutes=5)},
                            "attacker-secret-that-is-long-enough-32b", algorithm="HS256")
        assert User.verify_reset_password_token(forged) is None

    def test_tampered_token_is_rejected(self, make_user):
        token = make_user().get_reset_password_token()
        tampered = token[:-2] + ("aa" if token[-2:] != "aa" else "bb")
        assert User.verify_reset_password_token(tampered) is None

    @pytest.mark.parametrize("garbage", ["", "not-a-token", "a.b.c"])
    def test_garbage_token_is_rejected(self, app, garbage):
        assert User.verify_reset_password_token(garbage) is None

    def test_valid_token_for_unknown_user_returns_none(self, app):
        token = jwt.encode({"reset_password": 999_999,
                            "exp": datetime.now(timezone.utc) + timedelta(minutes=5)},
                           app.config["SECRET_KEY"], algorithm="HS256")
        assert User.verify_reset_password_token(token) is None

    @pytest.mark.xfail(strict=True, reason=(
        "Known defect found by this suite: User relationships are write-only "
        "without passive_deletes, so deleting a user raises InvalidRequestError."))
    def test_user_can_be_deleted(self, db, make_user):
        user = make_user()
        db.session.delete(user)
        db.session.commit()


class TestApiToken:
    def test_get_token_creates_32_char_hex_token(self, db, make_user):
        user = make_user()
        token = user.get_token()
        db.session.commit()
        assert len(token) == 32
        int(token, 16)  # raises if not hex

    def test_check_token_finds_user(self, db, make_user):
        user = make_user()
        token = user.get_token()
        db.session.commit()
        assert User.check_token(token) == user

    def test_get_token_reuses_unexpired_token(self, db, make_user):
        user = make_user()
        first = user.get_token()
        db.session.commit()
        assert user.get_token() == first

    def test_token_close_to_expiry_is_renewed(self, db, make_user):
        """Boundary: tokens expiring within 60 s are replaced."""
        user = make_user()
        first = user.get_token(expires_in=30)
        db.session.commit()
        assert user.get_token() != first

    def test_revoked_token_is_rejected(self, db, make_user):
        user = make_user()
        token = user.get_token()
        user.revoke_token()
        db.session.commit()
        assert User.check_token(token) is None

    def test_unknown_token_is_rejected(self, app):
        assert User.check_token("0" * 32) is None
