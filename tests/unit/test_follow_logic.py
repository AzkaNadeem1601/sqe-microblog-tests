"""Unit tests for following/unfollowing and the home-timeline query."""
from datetime import datetime, timedelta, timezone

import pytest

from app.models import Post

pytestmark = pytest.mark.unit


def test_new_user_follows_nobody(make_user):
    user = make_user()
    assert user.following_count() == 0
    assert user.followers_count() == 0


def test_follow_creates_relationship_both_ways(db, make_user):
    john, susan = make_user(), make_user()
    john.follow(susan)
    db.session.commit()
    assert john.is_following(susan)
    assert not susan.is_following(john)
    assert john.following_count() == 1
    assert susan.followers_count() == 1


def test_unfollow_removes_relationship(db, make_user):
    john, susan = make_user(), make_user()
    john.follow(susan)
    db.session.commit()
    john.unfollow(susan)
    db.session.commit()
    assert not john.is_following(susan)
    assert susan.followers_count() == 0


def test_following_twice_is_idempotent(db, make_user):
    john, susan = make_user(), make_user()
    john.follow(susan)
    john.follow(susan)
    db.session.commit()
    assert john.following_count() == 1


def test_unfollow_when_not_following_is_a_no_op(db, make_user):
    john, susan = make_user(), make_user()
    john.unfollow(susan)          # must not raise
    db.session.commit()
    assert john.following_count() == 0


def test_follower_counts_with_many_users(db, make_user):
    star = make_user()
    fans = [make_user() for _ in range(5)]
    for fan in fans:
        fan.follow(star)
    db.session.commit()
    assert star.followers_count() == 5
    assert all(fan.following_count() == 1 for fan in fans)


class TestFollowingPosts:
    @pytest.fixture
    def network(self, db, make_user):
        """john follows susan; mary is a stranger."""
        john, susan, mary = make_user(), make_user(), make_user()
        now = datetime.now(timezone.utc)
        posts = {
            "john": Post(body="from john", author=john,
                         timestamp=now + timedelta(seconds=1)),
            "susan": Post(body="from susan", author=susan,
                          timestamp=now + timedelta(seconds=3)),
            "mary": Post(body="from mary", author=mary,
                         timestamp=now + timedelta(seconds=2)),
        }
        db.session.add_all(posts.values())
        john.follow(susan)
        db.session.commit()
        return john, susan, mary, posts

    def timeline(self, db, user):
        return db.session.scalars(user.following_posts()).all()

    def test_timeline_includes_own_and_followed_posts(self, db, network):
        john, _, _, posts = network
        assert self.timeline(db, john) == [posts["susan"], posts["john"]]

    def test_timeline_excludes_strangers(self, db, network):
        john, _, _, posts = network
        assert posts["mary"] not in self.timeline(db, john)

    def test_timeline_is_newest_first(self, db, network):
        john, *_ = network
        stamps = [p.timestamp for p in self.timeline(db, john)]
        assert stamps == sorted(stamps, reverse=True)

    def test_user_with_no_posts_and_no_follows_has_empty_timeline(self, db, make_user):
        assert self.timeline(db, make_user()) == []

    def test_unfollowing_removes_posts_from_timeline(self, db, network):
        john, susan, _, posts = network
        john.unfollow(susan)
        db.session.commit()
        assert self.timeline(db, john) == [posts["john"]]
