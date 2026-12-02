import pytest
import requests
from playwright.sync_api import expect


@pytest.mark.functional
class TestAuthenticatedCustomerFlows:
    def test_authenticated_profile_page_accessible(self, authenticated_page, base_url, qa_credentials):
        """Verify logged-in customer accesses /profile without redirecting to /login."""
        authenticated_page.goto(f"{base_url}/profile", wait_until="domcontentloaded")
        authenticated_page.wait_for_timeout(1500)

        assert "/login" not in authenticated_page.url, (
            f"Authenticated user was unexpectedly redirected to {authenticated_page.url}"
        )
        body_text = authenticated_page.locator("body").inner_text()
        assert len(body_text.strip()) > 0

    def test_authenticated_orders_page_accessible(self, authenticated_page, base_url):
        """Verify logged-in customer can open /orders history view."""
        authenticated_page.goto(f"{base_url}/orders", wait_until="domcontentloaded")
        authenticated_page.wait_for_timeout(1500)

        assert "/login" not in authenticated_page.url, (
            f"Authenticated user redirected away from /orders to {authenticated_page.url}"
        )

    def test_authenticated_cart_to_checkout_navigation(self, authenticated_page, base_url):
        """Verify authenticated user can add a product to cart and reach /checkout without placing an order."""
        authenticated_page.goto(f"{base_url}/products", wait_until="domcontentloaded")
        expect(authenticated_page.get_by_text("Loading medical equipment...", exact=False)).to_be_hidden(timeout=45000)

        add_btn = authenticated_page.locator("button:has-text('Add to Cart')").first
        expect(add_btn).to_be_visible()
        add_btn.click()
        authenticated_page.wait_for_timeout(1000)

        authenticated_page.goto(f"{base_url}/checkout", wait_until="domcontentloaded")
        authenticated_page.wait_for_timeout(1500)

        assert "/checkout" in authenticated_page.url, (
            f"Expected authenticated user to remain on /checkout, got {authenticated_page.url}"
        )

        # Clean up cart via /cart so the QA account stays clean between runs
        authenticated_page.goto(f"{base_url}/cart", wait_until="domcontentloaded")
        authenticated_page.wait_for_timeout(1000)
        remove_btns = authenticated_page.locator("button:has-text('Remove'), button[aria-label*='remove' i]")
        while remove_btns.count() > 0:
            remove_btns.first.click()
            authenticated_page.wait_for_timeout(600)

    @pytest.mark.security
    def test_customer_role_blocked_from_admin_ui_and_api(self, authenticated_page, base_url, api_base_url, auth_session):
        """Verify non-admin authenticated customer cannot access /admin UI or /api/admin/users."""
        if auth_session["user"].get("role") == "admin":
            pytest.skip("QA test user has admin role; RBAC downgrade check requires standard customer user")

        authenticated_page.goto(f"{base_url}/admin", wait_until="domcontentloaded")
        authenticated_page.wait_for_timeout(1500)
        assert "/admin" not in authenticated_page.url, (
            f"RBAC DEFECT: Standard customer accessed {authenticated_page.url}"
        )

        res = requests.get(
            f"{api_base_url}/api/admin/users",
            headers={"Authorization": f"Bearer {auth_session['token']}"},
            timeout=30,
        )
        assert res.status_code in (401, 403), (
            f"RBAC API DEFECT: Standard customer received HTTP {res.status_code} on GET /api/admin/users"
        )
