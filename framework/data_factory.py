"""Test-data builders shared by unit, integration and UI tests.

Every generated username/email is unique, so tests never depend on each
other and can run in any order.
"""
import itertools
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from app import db
from app.models import Post, User

DEFAULT_PASSWORD = "Passw0rd!"
_counter = itertools.count(1)


def unique_name(prefix: str = "user") -> str:
    return f"{prefix}{next(_counter)}{uuid.uuid4().hex[:6]}"


@dataclass(frozen=True)
class UserData:
    """Plain credentials, safe to pass around outside an app context."""
    id: int
    username: str
    email: str
    password: str


def create_user(username: str | None = None, email: str | None = None,
                password: str = DEFAULT_PASSWORD,
                about_me: str | None = None) -> User:
    """Create and commit a User. Call inside an app context."""
    username = username or unique_name()
    user = User(username=username, email=email or f"{username}@example.com",
                about_me=about_me)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user


def create_posts(author: User, count: int, prefix: str = "post") -> list[Post]:
    """Create ``count`` posts, oldest first, one second apart."""
    start = datetime.now(timezone.utc) - timedelta(seconds=count)
    posts = [Post(body=f"{prefix} {i}", author=author,
                  timestamp=start + timedelta(seconds=i))
             for i in range(1, count + 1)]
    db.session.add_all(posts)
    db.session.commit()
    return posts


class Seeder:
    """Seeds the *live server's* database directly (fast set-up for UI tests)."""

    def __init__(self, flask_app):
        self.app = flask_app

    def user(self, username: str | None = None, password: str = DEFAULT_PASSWORD,
             about_me: str | None = None) -> UserData:
        with self.app.app_context():
            u = create_user(username=username, password=password,
                            about_me=about_me)
            return UserData(u.id, u.username, u.email, password)

    def posts(self, user: UserData, count: int, prefix: str = "post") -> list[str]:
        with self.app.app_context():
            author = db.session.get(User, user.id)
            return [p.body for p in create_posts(author, count, prefix)]

    def follow(self, follower: UserData, followed: UserData) -> None:
        with self.app.app_context():
            a = db.session.get(User, follower.id)
            b = db.session.get(User, followed.id)
            a.follow(b)
            db.session.commit()
