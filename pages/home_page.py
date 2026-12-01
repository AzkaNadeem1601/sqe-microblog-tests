from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage
from pages.components import PostList


class HomePage(BasePage):
    """The logged-in index page: greeting, post form and timeline."""
    PATH = "/index"

    POST_INPUT = (By.ID, "post")
    SUBMIT = (By.ID, "submit")

    def wait_until_loaded(self):
        self.wait.until(EC.text_to_be_present_in_element(self.HEADING, "Hi,"))
        return self

    @property
    def posts(self) -> PostList:
        return PostList(self)

    def write_post(self, text: str):
        self.type(self.POST_INPUT, text)
        return self

    def submit_post(self):
        self.click(self.SUBMIT)
        return self

    def publish(self, text: str):
        """Write and submit a post; waits for the confirmation flash."""
        self.write_post(text).submit_post()
        self.wait.until(EC.presence_of_element_located(self.FLASH_MESSAGES))
        return self.wait_until_loaded()

    def post_input_value(self) -> str:
        return self.value_of(self.POST_INPUT)

    def post_input_maxlength(self) -> int:
        return int(self.find(self.POST_INPUT).get_attribute("maxlength"))
