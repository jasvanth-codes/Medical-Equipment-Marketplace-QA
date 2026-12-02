from playwright.sync_api import Page, expect

class ProductsPage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url
        self.loading_banner = page.get_by_text("Loading medical equipment...", exact=False)
        self.product_links = page.locator(
            "a[href*='/product']:not([href='/products']), "
            "a:has-text('View Details'), "
            "button:has-text('View Details'), "
            "[class*='product-card' i] img, "
            "[class*='card' i] img"
        )
        self.search_input = page.locator("input[type='search'], input[placeholder*='Search' i]").first
        self.category_select = page.locator("select").nth(0)
        self.sort_select = page.locator("select").nth(1)

    def open(self):
        self.page.goto(f"{self.base_url}/products", wait_until="domcontentloaded")
        expect(self.loading_banner).to_be_hidden(timeout=45000)

    def open_first_product(self):
        self.product_links.first.wait_for(state="visible", timeout=15000)
        self.product_links.first.click()

    def search(self, query: str):
        self.search_input.fill(query)
        self.search_input.press("Enter")
