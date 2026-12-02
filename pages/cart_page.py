from playwright.sync_api import Page

class CartPage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url

    def open(self):
        self.page.goto(f"{self.base_url}/cart", wait_until="domcontentloaded")
