from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class ResetPasswordRequestPage(BasePage):
    PATH = "/auth/reset_password_request"

    EMAIL = (By.ID, "email")
    SUBMIT = (By.ID, "submit")

    def wait_until_loaded(self):
        self.wait.until(EC.presence_of_element_located(self.EMAIL))
        return self

    def request_reset(self, email: str):
        """Submit the form; on success the app redirects to the login page."""
        from pages.login_page import LoginPage
        self.type(self.EMAIL, email)
        self.click(self.SUBMIT)
        self.wait_for_path(LoginPage.PATH)
        return LoginPage(self.driver, self.base_url, self.timeout).wait_until_loaded()
