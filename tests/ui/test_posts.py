"""UI: writing posts, the explore page and pagination."""
import pytest

from pages import ExplorePage, HomePage, LoginPage, ProfilePage


@pytest.mark.smoke
def test_new_post_appears_at_top_of_timeline(logged_in):
    logged_in.publish("My very first post")
    assert "Your post is now live!" in logged_in.flash_messages()
    assert logged_in.posts.bodies()[0] == "My very first post"


def test_posts_are_listed_newest_first(logged_in):
    for text in ["first", "second", "third"]:
        logged_in.publish(text)
    assert logged_in.posts.bodies()[:3] == ["third", "second", "first"]


def test_post_form_is_cleared_after_publishing(logged_in):
    logged_in.publish("clear me")
    assert logged_in.post_input_value() == ""


def test_empty_post_is_blocked(logged_in):
    logged_in.submit_post()
    assert logged_in.validation_message(HomePage.POST_INPUT) != ""
    assert logged_in.posts.count() == 0


def test_post_input_limits_length_to_140(logged_in):
    """Boundary: the browser refuses characters past the 140 limit."""
    assert logged_in.post_input_maxlength() == 140
    logged_in.write_post("x" * 150)
    assert len(logged_in.post_input_value()) == 140


def test_post_of_exactly_140_characters_is_accepted(logged_in):
    body = "y" * 140
    logged_in.publish(body)
    assert logged_in.posts.bodies()[0] == body


def test_server_rejects_141_characters_when_browser_limit_bypassed(logged_in):
    """Defence in depth: remove the HTML maxlength and the server still validates."""
    logged_in.remove_attribute(HomePage.POST_INPUT, "maxlength")
    logged_in.write_post("z" * 141).submit_post()
    logged_in.wait.until(lambda d: logged_in.field_errors())
    assert any("140" in err for err in logged_in.field_errors())
    assert logged_in.posts.count() == 0


def test_posts_by_other_users_show_on_explore(page, seed, logged_in):
    author = seed.user()
    seed.posts(author, 1, prefix=f"hello from {author.username}")
    explore = logged_in.navbar.go_explore()
    assert f"hello from {author.username} 1" in explore.posts.bodies()
    assert author.username in explore.posts.authors()


def test_strangers_posts_are_not_on_home_timeline(seed, logged_in):
    stranger = seed.user()
    seed.posts(stranger, 1, prefix="stranger post")
    home = logged_in.navbar.go_home()
    assert "stranger post 1" not in home.posts.bodies()


class TestPagination:
    """Boundary: 25 posts fit on one page, the 26th goes to page 2."""

    @pytest.fixture
    def author_profile(self, page, seed):
        def _open(post_count):
            author = seed.user()
            seed.posts(author, post_count)
            page(LoginPage).open().login(author.username, author.password)
            return page(ProfilePage).open(username=author.username)
        return _open

    def test_exactly_25_posts_fit_on_one_page(self, author_profile):
        profile = author_profile(25)
        assert profile.posts.count() == 25
        assert not profile.posts.has_older()
        assert not profile.posts.has_newer()

    def test_26th_post_moves_to_second_page(self, author_profile):
        profile = author_profile(26)
        assert profile.posts.count() == 25
        assert profile.posts.has_older()
        profile.posts.go_older()
        assert profile.posts.bodies() == ["post 1"]       # the oldest post
        assert profile.posts.has_newer()
        assert not profile.posts.has_older()

    def test_page_beyond_the_end_is_empty(self, page, author_profile):
        profile = author_profile(3)
        profile.driver.get(profile.driver.current_url + "?page=99")
        profile.wait_until_loaded()
        assert profile.posts.count() == 0


def test_explore_page_title(logged_in, page):
    explore = page(ExplorePage).open()
    assert explore.title == "Explore - Microblog"
