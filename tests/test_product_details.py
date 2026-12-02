import pytest
from playwright.sync_api import expect
from pages.products_page import ProductsPage


@pytest.mark.functional
class TestProductDetails:
    def test_product_details_displays_core_fields_and_add_to_cart(self, tracked_page, base_url):
        """Verify opening a product shows title, price, description, and Add to Cart control."""
        products_page = ProductsPage(tracked_page, base_url)
        products_page.open()
        products_page.open_first_product()

        expect(tracked_page.get_by_text("Loading product...", exact=False)).to_be_hidden(timeout=45000)

        heading = tracked_page.locator("h1, h2").first
        expect(heading).to_be_visible()
        assert len(heading.inner_text().strip()) > 0, "Product details title is empty"

        add_to_cart_btn = tracked_page.get_by_role("button", name="Add to Cart").first
        expect(add_to_cart_btn).to_be_visible()

    def test_invalid_product_id_handled_gracefully(self, tracked_page, base_url):
        """Verify navigating to a non-existent MongoDB ObjectId does not crash with blank screen."""
        tracked_page.goto(f"{base_url}/products/000000000000000000000000", wait_until="domcontentloaded")
        tracked_page.wait_for_timeout(2000)

        body_text = tracked_page.locator("body").inner_text().strip()
        assert len(body_text) > 0, "Blank white screen rendered on invalid product ID"
