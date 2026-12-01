"""Unit tests for User.to_dict / from_dict and API pagination helpers."""
import pytest
import sqlalchemy as sa

from app.models import User

pytestmark = pytest.mark.unit


class TestToDict:
    def test_contains_public_fields(self, request_ctx, make_user):
        user = make_user(username="alice", about_me="hello")
        data = user.to_dict()
        assert data["username"] == "alice"
        assert data["about_me"] == "hello"
        assert data["post_count"] == 0
        assert data["follower_count"] == 0
        assert data["following_count"] == 0
        assert data["_links"]["self"] == f"/api/users/{user.id}"

    def test_email_is_hidden_by_default(self, request_ctx, make_user):
        assert "email" not in make_user().to_dict()

    def test_email_included_when_requested(self, request_ctx, make_user):
        user = make_user(email="private@example.com")
        assert user.to_dict(include_email=True)["email"] == "private@example.com"

    def test_last_seen_is_iso_8601_utc(self, request_ctx, make_user):
        assert make_user().to_dict()["last_seen"].endswith("+00:00")


class TestFromDict:
    def test_sets_known_fields(self):
        user = User()
        user.from_dict({"username": "bob", "email": "bob@example.com",
                        "about_me": "hi"})
        assert (user.username, user.email, user.about_me) == \
            ("bob", "bob@example.com", "hi")

    def test_ignores_unknown_and_protected_fields(self):
        user = User()
        user.from_dict({"username": "bob", "id": 999, "is_admin": True,
                        "password_hash": "x"})
        assert user.id is None
        assert user.password_hash is None
        assert not hasattr(user, "is_admin")

    def test_password_set_only_for_new_users(self):
        existing = User()
        existing.from_dict({"password": "secret"}, new_user=False)
        assert existing.password_hash is None

        new = User()
        new.from_dict({"password": "secret"}, new_user=True)
        assert new.check_password("secret")

    def test_empty_dict_changes_nothing(self):
        user = User(username="same")
        user.from_dict({})
        assert user.username == "same"


class TestCollectionDict:
    def test_pagination_metadata_and_links(self, request_ctx, make_user):
        for _ in range(5):
            make_user()
        data = User.to_collection_dict(sa.select(User), page=2, per_page=2,
                                       endpoint="api.get_users")
        assert len(data["items"]) == 2
        assert data["_meta"] == {"page": 2, "per_page": 2,
                                 "total_pages": 3, "total_items": 5}
        assert data["_links"]["next"] is not None
        assert data["_links"]["prev"] is not None

    def test_last_page_has_no_next_link(self, request_ctx, make_user):
        for _ in range(3):
            make_user()
        data = User.to_collection_dict(sa.select(User), page=2, per_page=2,
                                       endpoint="api.get_users")
        assert len(data["items"]) == 1
        assert data["_links"]["next"] is None

    def test_page_past_the_end_is_empty_not_an_error(self, request_ctx, make_user):
        make_user()
        data = User.to_collection_dict(sa.select(User), page=10, per_page=10,
                                       endpoint="api.get_users")
        assert data["items"] == []
