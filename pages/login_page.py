from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class LoginPage(BasePage):
    PATH = "/auth/login"

    USERNAME = (By.ID, "username")
    PASSWORD = (By.ID, "password")
    REMEMBER_ME = (By.ID, "remember_me")
    SUBMIT = (By.ID, "submit")
    REGISTER_LINK = (By.LINK_TEXT, "Click to Register!")
    RESET_LINK = (By.LINK_TEXT, "Click to Reset It")

    def wait_until_loaded(self):
        self.wait.until(EC.presence_of_element_located(self.USERNAME))
        return self

    def fill(self, username: str, password: str, remember: bool = False):
        self.type(self.USERNAME, username)
        self.type(self.PASSWORD, password)
        if remember and not self.find(self.REMEMBER_ME).is_selected():
            self.click(self.REMEMBER_ME)
        return self

    def submit(self):
        self.click(self.SUBMIT)
        return self

    def login(self, username: str, password: str, remember: bool = False):
        """Log in and return the HomePage (happy path)."""
        from pages.home_page import HomePage
        self.fill(username, password, remember).submit()
        self.wait.until(lambda d: "/auth/login" not in d.current_url)
        return HomePage(self.driver, self.base_url, self.timeout).wait_until_loaded()

    def login_expecting_failure(self, username: str, password: str):
        """Submit bad credentials; the app redirects back to this page."""
        self.fill(username, password).submit()
        self.wait.until(EC.presence_of_element_located(self.FLASH_MESSAGES))
        return self.wait_until_loaded()

    def go_to_register(self):
        from pages.register_page import RegisterPage
        self.click(self.REGISTER_LINK)
        return RegisterPage(self.driver, self.base_url, self.timeout).wait_until_loaded()

    def go_to_reset_password(self):
        from pages.reset_password_page import ResetPasswordRequestPage
        self.click(self.RESET_LINK)
        return ResetPasswordRequestPage(
            self.driver, self.base_url, self.timeout).wait_until_loaded()
