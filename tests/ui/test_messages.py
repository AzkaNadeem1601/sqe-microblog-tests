"""UI: private messages between users."""
import pytest

from pages import LoginPage, ProfilePage, SendMessagePage


@pytest.fixture
def recipient(seed):
    return seed.user()


@pytest.mark.smoke
def test_send_private_message(logged_in, page, recipient):
    profile = page(ProfilePage).open(username=recipient.username)
    composer = profile.go_to_send_message()
    assert composer.heading == f"Send Message to {recipient.username}"
    profile = composer.send("Hi there, this is private")
    assert "Your message has been sent." in profile.flash_messages()


def test_recipient_sees_message_in_inbox(logged_in, page, user, recipient):
    page(SendMessagePage).open(recipient=recipient.username).send("hello inbox")
    logged_in.navbar.logout().login(recipient.username, recipient.password)
    inbox = page(LoginPage).navbar.go_messages()
    assert "hello inbox" in inbox.messages.bodies()
    assert user.username in inbox.messages.authors()


def test_empty_message_is_blocked(logged_in, page, recipient):
    composer = page(SendMessagePage).open(recipient=recipient.username)
    composer.submit()
    assert composer.validation_message(SendMessagePage.MESSAGE) != ""
    assert composer.current_path.startswith("/send_message/")


def test_no_message_link_on_own_profile(logged_in):
    profile = logged_in.navbar.go_profile()
    assert not profile.is_present(ProfilePage.SEND_MESSAGE_LINK)
