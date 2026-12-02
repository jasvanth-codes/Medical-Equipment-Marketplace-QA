# Medical Equipment Marketplace - QA Automation Suite

End-to-end UI, API, Responsive, Security, and Performance automation framework built with Python, Playwright, and Pytest (Page Object Model) for https://medical-equipment-marketplace.netlify.app/.

## Project Structure
- pages/ : Page Object Model classes (Home, Products, Login, Cart, Admin)
- tests/ : Pytest suites (smoke, products, product_details, auth, cart, wishlist, api, security, responsive, performance, guards)
- utils/ : Configuration loader (config.py) and test data generators (test_data.py)
- reports/ : Self-contained pytest-html execution reports
- screenshots/ : Automatic full-page failure screenshots
- conftest.py : Fixtures for console error tracking, failed network logging, and failure screenshots
- pytest.ini : Pytest markers and default reporting configuration
- requirements.txt : Python dependencies

## Execution (Windows PowerShell)
1. Set-Location D:\Medical-Equipment-Marketplace-QA
2. .\venv\Scripts\Activate.ps1
3. pip install -r requirements.txt
4. playwright install
5. pytest --browser chromium --html=reports/MASTER_QA_AUDIT_REPORT.html --self-contained-html

## Verified Audit Findings (DEF-001 to DEF-006)
- DEF-001 (Critical): GET /api/admin/dashboard and GET /api/admin/users return HTTP 200 without JWT authentication.
- DEF-002 (Critical): GET /api/user/profile, GET /api/cart, and GET /api/wishlist lack protect middleware.
- DEF-003 (High): Frontend routes (/profile, /checkout, /orders, /admin/*) render directly without unauthenticated redirect to /login.
- DEF-004 (High): Malformed JWT Bearer token on protected routes triggers HTTP 500 instead of HTTP 401.
- DEF-005 (High): Broken product image /images/ecg.jpg on /products and relative /images/*.jpg assets on Home in WebKit.
- DEF-006 (Medium): /track-order route redirects silently to / instead of rendering Order Tracking or login prompt.