"""Reusable page components that appear on several pages."""
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver


class NavBar:
    """The top navigation bar from base.html."""

    HOME = (By.LINK_TEXT, "Home")
    EXPLORE = (By.LINK_TEXT, "Explore")
    LOGIN = (By.LINK_TEXT, "Login")
    LOGOUT = (By.LINK_TEXT, "Logout")
    PROFILE = (By.LINK_TEXT, "Profile")
    MESSAGES = (By.PARTIAL_LINK_TEXT, "Messages")
    SEARCH = (By.NAME, "q")

    def __init__(self, driver: WebDriver, base_url: str, timeout: int = 10):
        from pages.base_page import BasePage
        self._page = BasePage(driver, base_url, timeout)
        self.driver, self.base_url, self.timeout = driver, base_url, timeout

    def is_logged_in(self) -> bool:
        return self._page.is_present(self.LOGOUT)

    def visible_links(self) -> list[str]:
        links = self.driver.find_elements(By.CSS_SELECTOR, "nav a.nav-link")
        return [link.text.split("\n")[0].strip() for link in links]

    def go_home(self):
        from pages.home_page import HomePage
        self._page.click(self.HOME)
        return HomePage(self.driver, self.base_url, self.timeout).wait_until_loaded()

    def go_explore(self):
        from pages.explore_page import ExplorePage
        self._page.click(self.EXPLORE)
        return ExplorePage(self.driver, self.base_url, self.timeout).wait_until_loaded()

    def go_profile(self):
        from pages.profile_page import ProfilePage
        self._page.click(self.PROFILE)
        return ProfilePage(self.driver, self.base_url, self.timeout).wait_until_loaded()

    def go_messages(self):
        from pages.messages_page import MessagesPage
        self._page.click(self.MESSAGES)
        return MessagesPage(self.driver, self.base_url, self.timeout).wait_until_loaded()

    def logout(self):
        from pages.login_page import LoginPage
        self._page.click(self.LOGOUT)
        # logout redirects to / which then redirects anonymous users to login
        return LoginPage(self.driver, self.base_url, self.timeout).wait_until_loaded()


class PostList:
    """The list of posts rendered by _post.html, plus the pagination links."""

    POST_BODIES = (By.CSS_SELECTOR, "span[id^='post']")
    POST_AUTHORS = (By.CSS_SELECTOR, "a.user_popup")
    OLDER = (By.PARTIAL_LINK_TEXT, "Older")
    NEWER = (By.PARTIAL_LINK_TEXT, "Newer")

    def __init__(self, page):
        self.page = page

    def bodies(self) -> list[str]:
        return [e.text.strip() for e in self.page.find_all(self.POST_BODIES)]

    def authors(self) -> list[str]:
        return [e.text.strip() for e in self.page.find_all(self.POST_AUTHORS)]

    def count(self) -> int:
        return len(self.page.find_all(self.POST_BODIES))

    def _is_enabled(self, locator) -> bool:
        link = self.page.find(locator)
        item = link.find_element(By.XPATH, "./ancestor::li[1]")
        return "disabled" not in (item.get_attribute("class") or "")

    def has_older(self) -> bool:
        return self._is_enabled(self.OLDER)

    def has_newer(self) -> bool:
        return self._is_enabled(self.NEWER)

    def go_older(self):
        self.page.click(self.OLDER)
        self.page.wait_for_path("page=")
        return self.page.wait_until_loaded()

    def go_newer(self):
        self.page.click(self.NEWER)
        return self.page.wait_until_loaded()
