from playwright.sync_api import Page

class AdminPage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url

    def open_dashboard(self):
        self.page.goto(f"{self.base_url}/admin", wait_until="domcontentloaded")
