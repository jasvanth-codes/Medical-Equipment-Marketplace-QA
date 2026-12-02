import pytest
from playwright.sync_api import expect
from pages.login_page import LoginPage
from utils.test_data import INVALID_EMAILS, WEAK_PASSWORDS


@pytest.mark.functional
class TestAuthentication:
    def test_login_page_renders_form_controls(self, tracked_page, base_url):
        """Verify /login renders email, password, and submit controls."""
        login_page = LoginPage(tracked_page, base_url)
        login_page.open()
        expect(login_page.email_input).to_be_visible()
        expect(login_page.password_input).to_be_visible()
        expect(login_page.submit_button).to_be_visible()

    def test_login_with_invalid_credentials_rejected(self, tracked_page, base_url):
        """Verify login with non-existent credentials does not grant access."""
        login_page = LoginPage(tracked_page, base_url)
        login_page.open()
        login_page.login("nonexistent_qa_user_999@example.com", "WrongPass@123")
        tracked_page.wait_for_timeout(2000)

        assert "/login" in tracked_page.url, f"Expected to remain on /login after invalid login, navigated to {tracked_page.url}"

    def test_register_page_renders_and_validates_inputs(self, tracked_page, base_url):
        """Verify /register rejects empty submission and invalid email/weak password."""
        tracked_page.goto(f"{base_url}/register", wait_until="domcontentloaded")
        submit_btn = tracked_page.locator("button[type='submit']").first
        expect(submit_btn).to_be_visible()

        # Submit empty form
        submit_btn.click()
        tracked_page.wait_for_timeout(1000)
        assert "/register" in tracked_page.url, "Empty registration form unexpectedly redirected away from /register"

        # Fill invalid email and weak password
        email_input = tracked_page.locator("input[type='email'], input[name='email']").first
        pass_input = tracked_page.locator("input[type='password'], input[name='password']").first
        if email_input.count() > 0 and pass_input.count() > 0:
            email_input.fill(INVALID_EMAILS[0])
            pass_input.fill(WEAK_PASSWORDS[0])
            submit_btn.click()
            tracked_page.wait_for_timeout(1000)
            assert "/register" in tracked_page.url

    def test_forgot_password_page_accessible(self, tracked_page, base_url):
        """Verify /forgot-password loads an email recovery form."""
        tracked_page.goto(f"{base_url}/forgot-password", wait_until="domcontentloaded")
        email_input = tracked_page.locator("input[type='email'], input[name='email']").first
        expect(email_input).to_be_visible()

    def test_protected_routes_block_unauthenticated_users(self, tracked_page, base_url):
        """Verify unauthenticated access to /profile, /orders, and /admin redirects to /login."""
        for route in ["/profile", "/orders", "/admin"]:
            tracked_page.goto(f"{base_url}{route}", wait_until="domcontentloaded")
            tracked_page.wait_for_timeout(1500)
            assert "/login" in tracked_page.url, (
                f"SECURITY/ROUTING DEFECT: Unauthenticated visit to {route} did not redirect to /login "
                f"(landed on {tracked_page.url})"
            )
