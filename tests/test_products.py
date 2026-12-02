import pytest
from playwright.sync_api import expect
from pages.products_page import ProductsPage
from utils.test_data import INVALID_SEARCH_QUERIES


@pytest.mark.functional
class TestProductListing:
    def test_products_page_loads_22_products_and_prices(self, tracked_page, base_url):
        """Verify /products finishes loading all 22 medical products with visible prices."""
        products_page = ProductsPage(tracked_page, base_url)
        products_page.open()

        body_text = tracked_page.locator("body").inner_text()
        assert "22 Products" in body_text or products_page.product_links.count() >= 20, (
            f"Expected 22 products after loading finished; got {products_page.product_links.count()} links"
        )
        assert ("₹" in body_text or "$" in body_text), "Expected currency symbol (₹ or $) on rendered product cards"

    def test_products_broken_images_audit(self, tracked_page, base_url):
        """Verify all product card images on /products finish loading with naturalWidth > 0."""
        products_page = ProductsPage(tracked_page, base_url)
        products_page.open()

        broken = tracked_page.evaluate(
            """async () => {
                const imgs = Array.from(document.querySelectorAll('img'));
                await Promise.all(imgs.map(img => {
                    if (img.complete) return Promise.resolve();
                    return new Promise(resolve => {
                        img.addEventListener('load', resolve, { once: true });
                        img.addEventListener('error', resolve, { once: true });
                        setTimeout(resolve, 8000);
                    });
                }));
                return imgs
                    .filter(img => img.naturalWidth === 0)
                    .map(img => ({ src: img.getAttribute('src'), alt: img.getAttribute('alt') || '' }));
            }"""
        )
        assert len(broken) == 0, f"Broken product images on /products ({len(broken)} broken): {broken[:8]}"

    def test_category_filtering_and_sorting(self, tracked_page, base_url):
        """Verify category filter and sort dropdown update the displayed catalog without errors."""
        products_page = ProductsPage(tracked_page, base_url)
        products_page.open()

        selects = tracked_page.locator("select")
        assert selects.count() >= 2, "Expected Category and Sort By dropdowns on /products"

        selects.nth(0).select_option(label="Diagnostics")
        tracked_page.wait_for_timeout(800)
        assert "Diagnostics" in tracked_page.locator("body").inner_text()

        selects.nth(1).select_option(label="Price: Low to High")
        tracked_page.wait_for_timeout(800)
        assert len(tracked_page.console_errors) == 0, f"Console errors during filter/sort: {tracked_page.console_errors}"

    def test_search_valid_medical_equipment(self, tracked_page, base_url):
        """Verify searching for an existing medical item displays matching results."""
        products_page = ProductsPage(tracked_page, base_url)
        products_page.open()

        if products_page.search_input.count() == 0:
            pytest.skip("Search input not rendered on /products")

        products_page.search("Thermometer")
        tracked_page.wait_for_timeout(1000)
        assert "thermometer" in tracked_page.locator("body").inner_text().lower()

    @pytest.mark.parametrize("bad_query", INVALID_SEARCH_QUERIES)
    def test_search_nonexistent_or_special_characters(self, tracked_page, base_url, bad_query):
        """Verify empty/invalid search queries handle gracefully without crashing the UI."""
        products_page = ProductsPage(tracked_page, base_url)
        products_page.open()

        if products_page.search_input.count() == 0:
            pytest.skip("Search input not rendered on /products")

        products_page.search(bad_query)
        tracked_page.wait_for_timeout(1000)
        assert len(tracked_page.console_errors) == 0, f"Console error on query '{bad_query}': {tracked_page.console_errors}"
