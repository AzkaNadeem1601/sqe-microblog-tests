"""UI: navigation bar and page reachability."""
import pytest

from pages import ExplorePage, HomePage, LoginPage, MessagesPage, ProfilePage


def test_anonymous_navbar_shows_login_only(page):
    links = page(LoginPage).open().navbar.visible_links()
    assert "Login" in links
    assert "Logout" not in links
    assert "Profile" not in links


@pytest.mark.smoke
def test_logged_in_navbar_shows_user_links(logged_in):
    links = logged_in.navbar.visible_links()
    for expected in ["Home", "Explore", "Messages", "Profile", "Logout"]:
        assert expected in links
    assert "Login" not in links


@pytest.mark.parametrize("go,page_cls", [
    ("go_home", HomePage),
    ("go_explore", ExplorePage),
    ("go_profile", ProfilePage),
    ("go_messages", MessagesPage),
])
def test_navbar_links_open_the_right_page(logged_in, go, page_cls):
    target = getattr(logged_in.navbar, go)()
    assert isinstance(target, page_cls)


def test_brand_link_goes_home(logged_in, page):
    from selenium.webdriver.common.by import By
    explore = page(ExplorePage).open()
    explore.click((By.CSS_SELECTOR, "a.navbar-brand"))
    assert page(HomePage).wait_until_loaded().heading.startswith("Hi,")
