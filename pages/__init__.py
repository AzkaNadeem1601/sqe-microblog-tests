"""Page Object Model for the Microblog UI.

Page objects own locators and interactions; tests own assertions.
"""
from pages.base_page import BasePage
from pages.components import NavBar, PostList
from pages.edit_profile_page import EditProfilePage
from pages.explore_page import ExplorePage
from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.messages_page import MessagesPage, SendMessagePage
from pages.not_found_page import NotFoundPage
from pages.profile_page import ProfilePage
from pages.register_page import RegisterPage
from pages.reset_password_page import ResetPasswordRequestPage

__all__ = [
    "BasePage", "NavBar", "PostList", "EditProfilePage", "ExplorePage",
    "HomePage", "LoginPage", "MessagesPage", "SendMessagePage", "NotFoundPage",
    "ProfilePage", "RegisterPage", "ResetPasswordRequestPage",
]
