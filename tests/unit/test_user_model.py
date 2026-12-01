"""Unit tests for User password hashing, avatars and basic model behaviour."""
import pytest

from app.models import User

pytestmark = pytest.mark.unit


class TestPasswordHashing:
    def test_correct_password_is_accepted(self):
        user = User(username="susan", email="susan@example.com")
        user.set_password("cat")
        assert user.check_password("cat")

    @pytest.mark.parametrize("wrong", ["dog", "Cat", "cat ", "", "ca"])
    def test_wrong_password_is_rejected(self, wrong):
        user = User(username="susan", email="susan@example.com")
        user.set_password("cat")
        assert not user.check_password(wrong)

    def test_password_is_not_stored_in_plain_text(self):
        user = User(username="susan", email="susan@example.com")
        user.set_password("cat")
        assert user.password_hash != "cat"
        assert "cat" not in user.password_hash

    def test_same_password_gets_different_salted_hashes(self):
        a = User(username="a", email="a@example.com")
        b = User(username="b", email="b@example.com")
        a.set_password("same-password")
        b.set_password("same-password")
        assert a.password_hash != b.password_hash

    @pytest.mark.parametrize("password", [
        "x",                       # boundary: shortest non-empty password
        "p" * 500,                 # very long password
        "pässwörd-密码-🔒",         # unicode
        "  spaces around  ",
    ])
    def test_unusual_passwords_round_trip(self, password):
        user = User(username="u", email="u@example.com")
        user.set_password(password)
        assert user.check_password(password)

    def test_check_password_without_hash_raises(self):
        """Negative/error case: a user created without a password cannot log in."""
        user = User(username="nopass", email="nopass@example.com")
        with pytest.raises((AttributeError, TypeError)):
            user.check_password("anything")


class TestAvatar:
    def test_avatar_matches_gravatar_format(self):
        user = User(username="john", email="john@example.com")
        assert user.avatar(128) == (
            "https://www.gravatar.com/avatar/"
            "d4c74594d841139328695756648b6bd6?d=identicon&s=128")

    def test_avatar_is_case_insensitive_on_email(self):
        lower = User(username="a", email="john@example.com")
        upper = User(username="b", email="JOHN@Example.COM")
        assert lower.avatar(64) == upper.avatar(64)

    @pytest.mark.parametrize("size", [1, 36, 70, 128, 256, 2048])
    def test_avatar_size_is_passed_through(self, size):
        user = User(username="john", email="john@example.com")
        assert user.avatar(size).endswith(f"s={size}")

    def test_different_emails_give_different_avatars(self):
        a = User(username="a", email="a@example.com")
        b = User(username="b", email="b@example.com")
        assert a.avatar(80) != b.avatar(80)


class TestUserPersistence:
    def test_repr_contains_username(self):
        assert repr(User(username="mary", email="m@example.com")) == "<User mary>"

    def test_new_user_gets_last_seen_timestamp(self, db, make_user):
        user = make_user(username="fresh")
        assert user.last_seen is not None

    def test_posts_count_starts_at_zero_and_grows(self, make_user, make_posts):
        user = make_user()
        assert user.posts_count() == 0
        make_posts(user, 3)
        assert user.posts_count() == 3

    def test_duplicate_username_violates_unique_constraint(self, db, make_user):
        from sqlalchemy.exc import IntegrityError
        make_user(username="dupe", email="one@example.com")
        with pytest.raises(IntegrityError):
            make_user(username="dupe", email="two@example.com")
        db.session.rollback()
