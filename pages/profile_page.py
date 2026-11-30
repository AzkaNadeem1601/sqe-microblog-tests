import re

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage
from pages.components import PostList


class ProfilePage(BasePage):
    PATH = "/user/{username}"

    FOLLOW_BUTTON = (By.CSS_SELECTOR, "input[type='submit'][value='Follow']")
    UNFOLLOW_BUTTON = (By.CSS_SELECTOR, "input[type='submit'][value='Unfollow']")
    EDIT_PROFILE_LINK = (By.LINK_TEXT, "Edit your profile")
    SEND_MESSAGE_LINK = (By.LINK_TEXT, "Send private message")
    PROFILE_PARAGRAPHS = (By.CSS_SELECTOR, "table td p")
    COUNTS = (By.XPATH, "//p[contains(., 'followers') and contains(., 'following')]")

    def wait_until_loaded(self):
        self.wait.until(EC.text_to_be_present_in_element(self.HEADING, "User:"))
        return self

    @property
    def username(self) -> str:
        return self.heading.split(":", 1)[1].strip()

    @property
    def posts(self) -> PostList:
        return PostList(self)

    def paragraphs(self) -> list[str]:
        return [p.text.strip() for p in self.find_all(self.PROFILE_PARAGRAPHS)]

    def counts(self) -> tuple[int, int]:
        """(followers, following) parsed from '1 followers, 0 following'."""
        text = self.text_of(self.COUNTS)
        followers, following = map(int, re.findall(r"(\d+)", text)[:2])
        return followers, following

    def can_follow(self) -> bool:
        return self.is_present(self.FOLLOW_BUTTON)

    def can_unfollow(self) -> bool:
        return self.is_present(self.UNFOLLOW_BUTTON)

    def can_edit(self) -> bool:
        return self.is_present(self.EDIT_PROFILE_LINK)

    def follow(self):
        self.click(self.FOLLOW_BUTTON)
        self.wait.until(EC.presence_of_element_located(self.UNFOLLOW_BUTTON))
        return self.wait_until_loaded()

    def unfollow(self):
        self.click(self.UNFOLLOW_BUTTON)
        self.wait.until(EC.presence_of_element_located(self.FOLLOW_BUTTON))
        return self.wait_until_loaded()

    def go_to_edit_profile(self):
        from pages.edit_profile_page import EditProfilePage
        self.click(self.EDIT_PROFILE_LINK)
        return EditProfilePage(self.driver, self.base_url, self.timeout).wait_until_loaded()

    def go_to_send_message(self):
        from pages.messages_page import SendMessagePage
        self.click(self.SEND_MESSAGE_LINK)
        return SendMessagePage(self.driver, self.base_url, self.timeout).wait_until_loaded()
