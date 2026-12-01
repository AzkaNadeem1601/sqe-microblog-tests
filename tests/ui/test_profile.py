"""UI: viewing and editing a user profile."""
import pytest

from pages import EditProfilePage, ProfilePage


@pytest.fixture
def edit_page(logged_in, page):
    return page(EditProfilePage).open()


def test_own_profile_shows_edit_link_not_follow(logged_in, user):
    profile = logged_in.navbar.go_profile()
    assert profile.username == user.username
    assert profile.can_edit()
    assert not profile.can_follow()


@pytest.mark.smoke
def test_about_me_is_saved_and_shown_on_profile(edit_page, page, user):
    edit_page.fill(about_me="I test software for a living.").save()
    assert "Your changes have been saved." in edit_page.flash_messages()
    profile = page(ProfilePage).open(username=user.username)
    assert "I test software for a living." in profile.paragraphs()


def test_edit_form_is_prefilled_with_current_values(page, seed):
    user = seed.user(about_me="prefilled bio")
    from pages import LoginPage
    page(LoginPage).open().login(user.username, user.password)
    edit = page(EditProfilePage).open()
    assert edit.value_of(EditProfilePage.USERNAME) == user.username
    assert edit.about_me_value() == "prefilled bio"


def test_change_username(edit_page, page, user):
    new_name = user.username + "x"
    edit_page.fill(username=new_name).save()
    assert page(ProfilePage).open(username=new_name).username == new_name


def test_taken_username_is_rejected(edit_page, seed):
    other = seed.user()
    edit_page.fill(username=other.username).save()
    assert "Please use a different username." in edit_page.field_errors()


def test_about_me_of_140_characters_is_accepted(edit_page):
    edit_page.fill(about_me="a" * 140).save()
    assert "Your changes have been saved." in edit_page.flash_messages()


def test_server_rejects_about_me_over_140_characters(edit_page):
    edit_page.remove_attribute(EditProfilePage.ABOUT_ME, "maxlength")
    edit_page.fill(about_me="a" * 141).save()
    assert any("140" in err for err in edit_page.field_errors())


def test_unknown_user_profile_is_404(logged_in, page):
    from pages import NotFoundPage
    not_found = page(NotFoundPage).open_path("/user/this-user-does-not-exist")
    assert not_found.heading == "Not Found"
    assert not_found.go_back_home().heading.startswith("Hi,")
