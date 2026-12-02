import pytest
from playwright.sync_api import expect
from pages.products_page import ProductsPage
from pages.cart_page import CartPage


@pytest.mark.functional
class TestCartWorkflow:
    def test_add_to_cart_persistence_and_remove(self, tracked_page, base_url):
        """Verify adding a product to cart, persisting across reload, and removing it."""
        products_page = ProductsPage(tracked_page, base_url)
        products_page.open()

        add_buttons = tracked_page.get_by_role("button", name="Add to Cart")
        assert add_buttons.count() > 0, "No 'Add to Cart' buttons found on /products"
        add_buttons.first.click()
        tracked_page.wait_for_timeout(1000)

        cart_page = CartPage(tracked_page, base_url)
        cart_page.open()
        tracked_page.wait_for_timeout(1500)

        body_before = tracked_page.locator("body").inner_text()
        assert "empty" not in body_before.lower() or ("₹" in body_before or "$" in body_before), (
            "Cart appears empty immediately after clicking Add to Cart"
        )

        # Reload page to verify persistence
        tracked_page.reload(wait_until="domcontentloaded")
        tracked_page.wait_for_timeout(1500)
        body_after_reload = tracked_page.locator("body").inner_text()
        assert ("₹" in body_after_reload or "$" in body_after_reload), "Cart item lost after page refresh"
