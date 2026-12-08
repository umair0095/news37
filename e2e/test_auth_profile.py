import uuid

from . import config


def _unique(prefix: str = "e2e") -> str:
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def test_signup(app):
    username = _unique()
    app.go("/signup")
    app.type("signup-username", username)
    app.type("signup-email", f"{username}@example.com")
    app.set_date("signup-dob", "2000-01-15")
    app.type("signup-password1", "S3cure-Pass-123")
    app.type("signup-password2", "S3cure-Pass-123")
    app.click("signup-submit")
    app.visible("nav-logout")
    app.wait_text("nav-profile", username)


def test_login_and_logout(app):
    app.login(config.TEST_USERNAME, config.TEST_PASSWORD)
    app.wait_text("nav-profile", config.TEST_USERNAME)
    app.logout()
    assert not app.exists("nav-logout")


def test_login_with_wrong_password_shows_error(app):
    app.go("/login")
    app.type("login-username", config.TEST_USERNAME)
    app.type("login-password", "definitely-wrong")
    app.click("login-submit")
    app.visible("form-error")
    assert not app.exists("nav-logout")


def test_edit_profile(logged_in):
    app = logged_in
    new_email = f"{_unique('mail')}@example.com"
    app.go("/profile")
    app.type("profile-email", new_email)
    app.set_date("profile-dob", "1999-12-31")
    app.click("profile-save")
    app.visible("profile-success")

    app.go("/profile")
    app.wait_value("profile-email", new_email)
    app.wait_value("profile-dob", "1999-12-31")
