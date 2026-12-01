from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class EditProfilePage(BasePage):
    PATH = "/edit_profile"

    USERNAME = (By.ID, "username")
    ABOUT_ME = (By.ID, "about_me")
    SUBMIT = (By.ID, "submit")

    def wait_until_loaded(self):
        self.wait.until(EC.presence_of_element_located(self.ABOUT_ME))
        return self

    def fill(self, username: str | None = None, about_me: str | None = None):
        if username is not None:
            self.type(self.USERNAME, username)
        if about_me is not None:
            self.type(self.ABOUT_ME, about_me)
        return self

    def save(self):
        self.click(self.SUBMIT)
        self.wait.until(lambda d: self.flash_messages() or self.field_errors())
        return self.wait_until_loaded()

    def about_me_value(self) -> str:
        return self.value_of(self.ABOUT_ME)
