from playwright.sync_api import Page

class LoginPage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url
        self.email_input = page.locator("input[type='email'], input[name='email']").first
        self.password_input = page.locator("input[type='password'], input[name='password']").first
        self.submit_button = page.locator("button[type='submit']").first

    def open(self):
        self.page.goto(f"{self.base_url}/login", wait_until="domcontentloaded")

    def login(self, email: str, password: str):
        self.email_input.fill(email)
        self.password_input.fill(password)
        self.submit_button.click()
