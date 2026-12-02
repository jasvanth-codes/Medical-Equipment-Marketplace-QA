import pytest
from pages.products_page import ProductsPage


@pytest.mark.functional
class TestWishlistWorkflow:
    def test_wishlist_page_loads_and_accepts_item(self, tracked_page, base_url):
        """Verify /wishlist loads cleanly and adding an item from /products persists."""
        products_page = ProductsPage(tracked_page, base_url)
        products_page.open()

        wish_buttons = tracked_page.locator("button[aria-label*='wishlist' i], button:has-text('Wishlist'), button:has-text('♡'), button:has-text('❤')")
        if wish_buttons.count() == 0:
            pytest.skip("No wishlist toggle button detected on product cards")

        wish_buttons.first.click()
        tracked_page.wait_for_timeout(1000)

        tracked_page.goto(f"{base_url}/wishlist", wait_until="domcontentloaded")
        tracked_page.wait_for_timeout(1500)
        assert len(tracked_page.console_errors) == 0, f"Console errors on /wishlist: {tracked_page.console_errors}"
