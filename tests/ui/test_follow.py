"""UI: following and unfollowing other users."""
import pytest

from pages import ProfilePage


@pytest.fixture
def other_profile(logged_in, page, seed):
    """Profile page of another user, opened by the logged-in user."""
    other = seed.user()
    seed.posts(other, 2, prefix=f"{other.username} says")
    return other, page(ProfilePage).open(username=other.username)


@pytest.mark.smoke
def test_follow_user(other_profile):
    other, profile = other_profile
    assert profile.can_follow()
    profile.follow()
    assert f"You are following {other.username}!" in profile.flash_messages()
    assert profile.counts() == (1, 0)
    assert profile.can_unfollow()


def test_followed_users_posts_appear_on_home_timeline(other_profile, page):
    other, profile = other_profile
    home = profile.navbar.go_home()
    assert f"{other.username} says 1" not in home.posts.bodies()

    profile = page(ProfilePage).open(username=other.username)
    profile.follow()
    home = profile.navbar.go_home()
    assert f"{other.username} says 2" in home.posts.bodies()
    assert f"{other.username} says 1" in home.posts.bodies()


def test_unfollow_user(other_profile):
    other, profile = other_profile
    profile.follow()
    profile.unfollow()
    assert f"You are not following {other.username}." in profile.flash_messages()
    assert profile.counts() == (0, 0)
    assert profile.can_follow()


def test_following_count_on_own_profile(other_profile, user, page):
    _, profile = other_profile
    profile.follow()
    me = page(ProfilePage).open(username=user.username)
    assert me.counts() == (0, 1)
