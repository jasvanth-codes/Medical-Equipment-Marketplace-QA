from playwright.sync_api import Page

class HomePage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url
        self.nav_links = page.locator("nav a, header a")
        self.search_input = page.locator("input[type='search'], input[placeholder*='Search' i]").first
        self.product_cards = page.locator("a[href*='/product']")
        self.footer = page.locator("footer").first

    def open(self):
        self.page.goto(self.base_url, wait_until="domcontentloaded")

    def get_broken_images(self):
        return self.page.evaluate(
            """() => Array.from(document.querySelectorAll('img'))
                .filter(img => !img.complete || img.naturalWidth === 0)
                .map(img => ({ src: img.getAttribute('src'), alt: img.getAttribute('alt') || '' }))"""
        )
