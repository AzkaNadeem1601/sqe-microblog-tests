from pages.base_page import BasePage
from pages.components import PostList


class ExplorePage(BasePage):
    """All posts from all users (same template as home, without the form)."""
    PATH = "/explore"

    @property
    def posts(self) -> PostList:
        return PostList(self)
