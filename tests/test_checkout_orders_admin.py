import pytest


@pytest.mark.functional
class TestCheckoutOrdersAdminGuards:
    @pytest.mark.parametrize(
        "route",
        [
            "/checkout",
            "/orders",
            "/orders/test-order-123/track",
            "/admin",
            "/admin/products",
            "/admin/orders",
            "/admin/users",
        ],
    )
    def test_restricted_pages_enforce_authentication(self, tracked_page, base_url, route):
        """Verify restricted checkout, order, and admin routes redirect unauthenticated users to /login."""
        tracked_page.goto(f"{base_url}{route}", wait_until="domcontentloaded")
        tracked_page.wait_for_timeout(1500)

        assert "/login" in tracked_page.url, (
            f"ACCESS CONTROL DEFECT: Unauthenticated user accessed {route} directly "
            f"(current URL: {tracked_page.url})"
        )
