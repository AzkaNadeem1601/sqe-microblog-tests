from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class RegisterPage(BasePage):
    PATH = "/auth/register"

    USERNAME = (By.ID, "username")
    EMAIL = (By.ID, "email")
    PASSWORD = (By.ID, "password")
    PASSWORD2 = (By.ID, "password2")
    SUBMIT = (By.ID, "submit")

    FIELDS = {"username": USERNAME, "email": EMAIL,
              "password": PASSWORD, "password2": PASSWORD2}

    def wait_until_loaded(self):
        self.wait.until(EC.presence_of_element_located(self.EMAIL))
        return self

    def fill(self, username="", email="", password="", password2=None):
        self.type(self.USERNAME, username)
        self.type(self.EMAIL, email)
        self.type(self.PASSWORD, password)
        self.type(self.PASSWORD2, password if password2 is None else password2)
        return self

    def submit(self):
        self.click(self.SUBMIT)
        return self

    def register(self, username, email, password):
        """Happy path: returns the LoginPage the app redirects to."""
        from pages.login_page import LoginPage
        self.fill(username, email, password).submit()
        self.wait_for_path(LoginPage.PATH)
        return LoginPage(self.driver, self.base_url, self.timeout).wait_until_loaded()

    def register_expecting_errors(self, username, email, password, password2=None):
        """Server-side validation failure: same page re-rendered with errors."""
        self.fill(username, email, password, password2).submit()
        self.wait.until(EC.presence_of_element_located(self.FIELD_ERRORS))
        return self
