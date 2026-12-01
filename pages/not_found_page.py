from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class NotFoundPage(BasePage):
    BACK_LINK = (By.LINK_TEXT, "Back")

    def open_path(self, path: str):
        self.driver.get(self.base_url + path)
        return self.wait_until_loaded()

    def go_back_home(self):
        from pages.home_page import HomePage
        self.click(self.BACK_LINK)
        return HomePage(self.driver, self.base_url, self.timeout).wait_until_loaded()
