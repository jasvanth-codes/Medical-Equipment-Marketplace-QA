import pytest
import requests


@pytest.mark.security
class TestSecurityAudit:
    def test_admin_dashboard_and_users_require_auth(self, api_base_url):
        """Verify /api/admin/dashboard and /api/admin/users block unauthenticated callers."""
        failures = []
        for path in ["/api/admin/dashboard", "/api/admin/users"]:
            res = requests.get(f"{api_base_url}{path}", timeout=30)
            if res.status_code not in (401, 403):
                failures.append(f"{path} returned HTTP {res.status_code}: {res.text[:150]}")
        assert not failures, f"Broken Access Control on Admin APIs: {failures}"

    def test_user_profile_and_cart_wishlist_require_auth(self, api_base_url):
        """Verify /api/user/profile, /api/cart, and /api/wishlist enforce authentication."""
        unprotected = []
        for path in ["/api/user/profile", "/api/cart", "/api/wishlist"]:
            res = requests.get(f"{api_base_url}{path}", timeout=30)
            if res.status_code == 200:
                unprotected.append(f"{path} returned HTTP 200 without Authorization token")
        assert not unprotected, f"Missing auth middleware on user-specific APIs: {unprotected}"

    def test_forged_jwt_rejected_on_protected_routes(self, api_base_url):
        """Verify malformed/forged Bearer tokens are rejected with 401 on protected routes."""
        headers = {"Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.forged.signature"}
        res = requests.get(f"{api_base_url}/api/orders", headers=headers, timeout=30)
        assert res.status_code in (401, 403), f"Expected 401/403 for forged JWT, got {res.status_code}"

    def test_reflected_xss_payload_in_search_query_not_executed(self, tracked_page, base_url):
        """Verify XSS payload in search/query parameters is escaped and triggers no alert dialog."""
        dialog_triggered = []
        tracked_page.on("dialog", lambda dialog: (dialog_triggered.append(dialog.message), dialog.dismiss()))

        payload = "<script>alert('XSS')</script>"
        tracked_page.goto(f"{base_url}/products?search={payload}", wait_until="domcontentloaded")
        tracked_page.wait_for_timeout(1500)
        assert len(dialog_triggered) == 0, f"CRITICAL XSS: Script dialog executed: {dialog_triggered}"
