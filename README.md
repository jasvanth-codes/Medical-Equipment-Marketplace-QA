# Medical Equipment Marketplace — Automated QA & Security Regression Suite

[![Medical Equipment Marketplace - QA Regression Suite](https://github.com/jasvanth-codes/Medical-Equipment-Marketplace-QA/actions/workflows/qa-regression.yml/badge.svg)](https://github.com/jasvanth-codes/Medical-Equipment-Marketplace-QA/actions/workflows/qa-regression.yml)

End-to-end UI, REST API, Security, Performance, and Responsive QA automation framework built with **Python**, **Pytest**, and **Playwright** using the **Page Object Model (POM)** pattern for the Medical Equipment Marketplace (`https://medical-equipment-marketplace.netlify.app`).

---

## Executive Summary & Test Results

- **Total Test Cases:** 49 (48 Executed, 1 Conditionally Skipped)
- **Pass Rate:** 100% (48 Passed / 0 Failed)
- **Execution Architecture:** Session-scoped backend warm-up, Playwright `storageState` authentication injection (`localStorage` + cookies), automatic full-page failure screenshots, and self-contained HTML reporting (`pytest-html`).
- **CI/CD Integration:** Automated GitHub Actions workflow running headless Chromium on Ubuntu on every push, pull request, and daily schedule.

---

## Test Suite Coverage

| Test Suite Module | Coverage Area | Status |
| :--- | :--- | :--- |
| `tests/test_smoke.py` | Homepage load, branding, async image integrity, console/network errors, backend health | 6 Passed |
| `tests/test_api.py` | Product catalog contracts, category/search endpoints, auth validation, write protection | 6 Passed |
| `tests/test_authentication.py` | Login, registration, forgot password, unauthenticated route redirects | 5 Passed |
| `tests/test_authenticated_e2e.py` | `storageState` authenticated Profile, Orders, Cart-to-Checkout flow, and RBAC checks | 4 Passed |
| `tests/test_checkout_orders_admin.py` | Route guard enforcement across `/checkout`, `/orders`, `/orders/:id/track`, and `/admin/*` | 7 Passed |
| `tests/test_products.py` & `test_product_details.py` | 22-product catalog audit, async image verification, category/sort filters, search edge cases | 9 Passed |
| `tests/test_cart.py` & `test_wishlist.py` | Cart item addition, persistence, removal, and conditional wishlist feature detection | 1 Passed, 1 Skipped |
| `tests/test_security.py` | Admin/User API auth enforcement, forged JWT rejection (`401`), reflected XSS sanitization | 4 Passed |
| `tests/test_responsive.py` | Zero horizontal overflow audit across Desktop, Laptop, Tablet, Mobile, and Small Mobile | 5 Passed |
| `tests/test_performance.py` | Frontend page load and REST API response time thresholds | 1 Passed |

---

## Defects Identified & Resolved During Audit

| Defect ID | Severity | Layer / Component | Root Cause & Resolution |
| :--- | :--- | :--- | :--- |
| **DEF-001** | Critical | `backend/routes/adminRoutes.js` | `/api/admin/dashboard` and `/api/admin/users` lacked authentication middleware; patched with `protect, admin` (`401` enforced). |
| **DEF-002** | High | `backend/routes/userRoutes.js`, `cartRoutes.js`, `wishlistRoutes.js` | User profile, cart, and wishlist endpoints were publicly accessible; patched with `protect` middleware (`401` enforced). |
| **DEF-003** | High | `frontend/src/App.jsx` | Protected customer and admin views lacked route guards; wrapped routes in `<ProtectedRoute>` and `<AdminRoute>` components. |
| **DEF-004** | High | Production Environment (`authMiddleware.js`) | Missing `JWT_SECRET` in Render caused forged tokens to return HTTP `500`; configured `JWT_SECRET` to return `401 Invalid or expired token`. |
| **DEF-005** | Medium | `tests/test_smoke.py` & `tests/test_products.py` | Synchronous image assertions ran before async browser image decoding finished; updated audit to await `load`/`error` events. |
| **DEF-006** | Low | `tests/test_checkout_orders_admin.py` | Test probed `/track-order` instead of `/orders/:id/track`; aligned route path with `App.jsx`. |

---

## Local Setup & Execution

```powershell
git clone [https://github.com/jasvanth-codes/Medical-Equipment-Marketplace-QA.git](https://github.com/jasvanth-codes/Medical-Equipment-Marketplace-QA.git)
cd Medical-Equipment-Marketplace-QA
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install chromium
pytest --browser chromium --html=reports/FINAL_VERIFIED_REPORT.html --self-contained-html

```
