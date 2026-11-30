from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage
from pages.components import PostList


class SendMessagePage(BasePage):
    PATH = "/send_message/{recipient}"

    MESSAGE = (By.ID, "message")
    SUBMIT = (By.ID, "submit")

    def wait_until_loaded(self):
        self.wait.until(EC.presence_of_element_located(self.MESSAGE))
        return self

    def write(self, text: str):
        self.type(self.MESSAGE, text)
        return self

    def submit(self):
        self.click(self.SUBMIT)
        return self

    def send(self, text: str):
        """Send a message; the app redirects to the recipient's profile."""
        from pages.profile_page import ProfilePage
        self.write(text).submit()
        return ProfilePage(self.driver, self.base_url, self.timeout).wait_until_loaded()


class MessagesPage(BasePage):
    """Inbox of private messages received by the logged-in user."""
    PATH = "/messages"

    def wait_until_loaded(self):
        self.wait.until(EC.text_to_be_present_in_element(self.HEADING, "Messages"))
        return self

    @property
    def messages(self) -> PostList:
        return PostList(self)
