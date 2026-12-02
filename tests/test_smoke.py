import pytest
import requests
from playwright.sync_api import expect


@pytest.mark.smoke
class TestSmokeAudit:
    def test_backend_warmup_and_products_api(self, api_base_url):
        """Verify /api/products returns the 22 medical equipment products."""
        res = requests.get(f"{api_base_url}/api/products", timeout=60)
        assert res.status_code == 200, f"Expected 200 from /api/products, got {res.status_code}: {res.text[:200]}"
        payload = res.json()
        products = payload if isinstance(payload, list) else payload.get("products", payload.get("data", []))
        assert isinstance(products, list)
        assert len(products) == 22, f"Expected 22 products, got {len(products)}"

    def test_homepage_loads_and_renders_branding(self, tracked_page, base_url):
        """Verify home page loads with HTTP < 400, valid title, and visible header/nav."""
        response = tracked_page.goto(base_url, wait_until="domcontentloaded")
        assert response is not None
        assert response.status < 400
        assert tracked_page.title().strip() != ""
        expect(tracked_page.locator("nav, header").first).to_be_visible()

    def test_homepage_no_broken_images(self, tracked_page, base_url):
        """Verify every rendered <img> on the Home page finishes loading with naturalWidth > 0."""
        tracked_page.goto(base_url, wait_until="domcontentloaded")
        expect(tracked_page.get_by_text("Loading Products...", exact=False)).to_be_hidden(timeout=45000)

        broken_images = tracked_page.evaluate(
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
                    .map(img => ({
                        src: img.getAttribute('src'),
                        alt: img.getAttribute('alt') || '(no alt)'
                    }));
            }"""
        )
        assert len(broken_images) == 0, f"Broken images detected on Home page: {broken_images}"

    def test_homepage_no_console_or_network_errors(self, tracked_page, base_url):
        """Verify no uncaught console errors or failed HTTP requests occur on initial load."""
        tracked_page.goto(base_url, wait_until="domcontentloaded")
        tracked_page.wait_for_timeout(2000)
        assert len(tracked_page.console_errors) == 0, f"Console errors: {tracked_page.console_errors}"
        assert len(tracked_page.failed_requests) == 0, f"Failed network requests: {tracked_page.failed_requests}"

    def test_navigate_to_products_and_open_product_details(self, tracked_page, base_url):
        """Verify user can navigate to /products and open a product detail page."""
        tracked_page.goto(f"{base_url}/products", wait_until="domcontentloaded")
        expect(tracked_page.get_by_text("Loading medical equipment...", exact=False)).to_be_hidden(timeout=45000)

        view_btn = tracked_page.locator("button:has-text('View Details'), [class*='product-card' i] img").first
        view_btn.click()
        tracked_page.wait_for_load_state("domcontentloaded")
        assert "/products/" in tracked_page.url, f"Expected product detail URL, got {tracked_page.url}"

    @pytest.mark.security
    def test_unauthenticated_admin_endpoints_check(self, api_base_url):
        """Verify /api/admin/users rejects unauthenticated requests with 401/403."""
        res = requests.get(f"{api_base_url}/api/admin/users", timeout=60)
        assert res.status_code in (401, 403), (
            f"SECURITY DEFECT: Unauthenticated GET /api/admin/users returned HTTP {res.status_code}"
        )
