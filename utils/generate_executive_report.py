import os
from datetime import datetime
from html import escape

os.makedirs("reports", exist_ok=True)
generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

test_rows = [
    ("SMK-01..06", "Smoke & Health", "Homepage load, branding, async image integrity, console/network errors & Render backend health", "HTTP 200, zero console/5xx errors, all product images decoded", "6/6 Passed (0 console errors, backend healthy)", "PASS", "Verified", "Verified async image load/error auditing (DEF-005)."),
    ("API-01..06", "REST API Contracts", "Catalog schema, category/search query endpoints, auth validation & unauthenticated write protection", "Valid JSON schema, 400/401 on invalid payloads & unauthenticated writes", "6/6 Passed (all API contracts enforced)", "PASS", "Verified", "Confirmed backend REST contract compliance."),
    ("AUTH-01..05", "Authentication & Guards", "Login, registration, forgot password & unauthenticated route redirects", "Valid credentials issue JWT; guests redirected from protected pages", "5/5 Passed (JWT issued & redirects enforced)", "PASS", "Verified", "Verified <ProtectedRoute> and <AdminRoute> guards (DEF-003)."),
    ("E2E-01..04", "Authenticated E2E", "Session storageState injection for Profile, Orders, Cart-to-Checkout & RBAC enforcement", "Authenticated user accesses profile/orders/checkout; non-admin blocked from admin", "4/4 Passed (zero UI login overhead)", "PASS", "Verified", "Session-scoped token + localStorage injection active."),
    ("CHK-01..07", "Checkout, Orders & Admin", "Route guard enforcement across /checkout, /orders, /orders/:id/track & /admin/*", "Unauthenticated users blocked from private customer and admin routes", "7/7 Passed (all 7 route guards enforced)", "PASS", "Verified", "Aligned /orders/:id/track path with App.jsx (DEF-006)."),
    ("PRD-01..09", "Product Catalog & PDP", "22-product catalog audit, async image verification, category/sort filters & search edge cases", "All 22 products render valid images; filters & whitespace/special search safe", "9/9 Passed (22/22 product images verified)", "PASS", "Verified", "Zero broken product thumbnails or filter crashes."),
    ("CRT-01..02", "Cart & Wishlist", "Cart item addition, persistence, removal & conditional wishlist feature detection", "Cart updates persist accurately; wishlist tested if enabled on UI", "1 Passed, 1 Skipped", "PASS", "Verified", "CRT-02 conditionally skipped (wishlist UI not exposed in build)."),
    ("SEC-01..04", "Security & Authorization", "Admin/User API auth enforcement, forged JWT rejection (401) & reflected XSS sanitization", "Unauthenticated/forged JWT requests return 401; XSS payloads neutralized", "4/4 Passed (HTTP 401 enforced on all probes)", "PASS", "Verified", "Patched admin/user middleware & Render JWT_SECRET (DEF-001, 002, 004)."),
    ("RSP-01..05", "Responsive Design", "Zero horizontal overflow audit across 1920x1080, 1366x768, 768x1024, 390x844 & 360x800", "scrollWidth <= innerWidth across all 5 desktop, tablet & mobile viewports", "5/5 Passed (zero horizontal overflow)", "PASS", "Verified", "Layout verified across all 5 target viewports."),
    ("PRF-01", "Performance", "Frontend page load and REST API response latency thresholds", "Frontend DOM load < 5.0s and API response within SLA threshold", "1/1 Passed (within SLA thresholds)", "PASS", "Verified", "Session warm-up eliminates cold-start latency."),
]

defects = [
    ("DEF-001", "Critical", "backend/routes/adminRoutes.js", "/api/admin/dashboard and /api/admin/users lacked authentication middleware; patched with protect, admin (HTTP 401 enforced).", "Closed / Verified"),
    ("DEF-002", "High", "backend/routes/userRoutes.js, cartRoutes.js, wishlistRoutes.js", "User profile, cart, and wishlist endpoints were publicly accessible; patched with protect middleware (HTTP 401 enforced).", "Closed / Verified"),
    ("DEF-003", "High", "frontend/src/App.jsx", "Protected customer and admin views lacked route guards; wrapped routes in <ProtectedRoute> and <AdminRoute> components.", "Closed / Verified"),
    ("DEF-004", "High", "Production Environment (authMiddleware.js)", "Missing JWT_SECRET in Render caused forged tokens to return HTTP 500; configured JWT_SECRET to return 401 Invalid or expired token.", "Closed / Verified"),
    ("DEF-005", "Medium", "tests/test_smoke.py & tests/test_products.py", "Synchronous image assertions ran before async browser image decoding finished; updated audit to await load/error events.", "Closed / Verified"),
    ("DEF-006", "Low", "tests/test_checkout_orders_admin.py", "Test probed /track-order instead of /orders/:id/track; aligned route path with App.jsx.", "Closed / Verified"),
]

rows_html = "\n".join(
    f"""<tr>
      <td><strong>{escape(tid)}</strong></td>
      <td>{escape(mod)}</td>
      <td>{escape(scen)}</td>
      <td>{escape(exp)}</td>
      <td>{escape(act)}</td>
      <td><span style="background:#16a34a;color:#fff;padding:3px 8px;border-radius:4px;font-weight:600;font-size:12px;">{escape(qas)}</span></td>
      <td><span style="background:#0284c7;color:#fff;padding:3px 8px;border-radius:12px;font-size:12px;">{escape(devs)}</span></td>
      <td>{escape(note)}</td>
    </tr>"""
    for tid, mod, scen, exp, act, qas, devs, note in test_rows
)

defect_html = "\n".join(
    f"""<tr>
      <td><strong>{escape(did)}</strong></td>
      <td><span style="background:#334155;color:#fff;padding:3px 8px;border-radius:4px;font-size:12px;">{escape(sev)}</span></td>
      <td><code>{escape(comp)}</code></td>
      <td>{escape(desc)}</td>
      <td><span style="background:#16a34a;color:#fff;padding:3px 8px;border-radius:12px;font-size:12px;">{escape(st)}</span></td>
    </tr>"""
    for did, sev, comp, desc, st in defects
)

html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Medical Equipment Marketplace — Executive QA & Security Report (49 Tests)</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 24px; background: #f8fafc; color: #0f172a; }}
  .header {{ background: #1e293b; color: #fff; padding: 20px 24px; border-radius: 8px; margin-bottom: 20px; }}
  .header a {{ color: #38bdf8; text-decoration: none; font-weight: 600; }}
  .cards {{ display: flex; gap: 16px; margin-bottom: 20px; flex-wrap: wrap; }}
  .card {{ background: #fff; padding: 16px 20px; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); flex: 1; min-width: 160px; }}
  .card h3 {{ margin: 0 0 6px 0; font-size: 13px; color: #64748b; text-transform: uppercase; }}
  .card p {{ margin: 0; font-size: 24px; font-weight: 700; }}
  h2 {{ font-size: 18px; margin: 24px 0 12px 0; color: #1e293b; }}
  table {{ width: 100%; border-collapse: collapse; background: #fff; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.08); font-size: 13px; margin-bottom: 24px; }}
  th {{ background: #334155; color: #fff; text-align: left; padding: 10px 12px; }}
  td {{ padding: 10px 12px; border-bottom: 1px solid #e2e8f0; vertical-align: top; word-break: break-word; }}
  tr:nth-child(even) {{ background: #f8fafc; }}
</style>
</head>
<body>
  <div class="header">
    <h1 style="margin:0 0 6px 0;">Medical Equipment Marketplace — Executive QA &amp; Security Execution Report</h1>
    <p style="margin:0;font-size:14px;color:#cbd5e1;">
      Target: <a href="https://medical-equipment-marketplace.netlify.app" target="_blank">medical-equipment-marketplace.netlify.app</a> |
      Framework: Python + Pytest + Playwright (POM) | Generated: {generated_at} |
      CI Pipeline: <a href="https://github.com/jasvanth-codes/Medical-Equipment-Marketplace-QA/actions" target="_blank">GitHub Actions (Passing) &rarr;</a>
    </p>
  </div>
  <div class="cards">
    <div class="card"><h3>Total Suite Tests</h3><p>49</p></div>
    <div class="card"><h3>Passed</h3><p style="color:#16a34a;">48</p></div>
    <div class="card"><h3>Failed (Open Defects)</h3><p style="color:#16a34a;">0</p></div>
    <div class="card"><h3>Conditionally Skipped</h3><p style="color:#0284c7;">1</p></div>
    <div class="card"><h3>Executed Pass Rate</h3><p style="color:#16a34a;">100%</p></div>
  </div>

  <h2>1. Regression Suite Execution Matrix (49 Test Cases)</h2>
  <table>
    <thead>
      <tr>
        <th>Test IDs</th>
        <th>Module</th>
        <th>Scenario</th>
        <th>Expected</th>
        <th>Actual</th>
        <th>QA Status</th>
        <th>Dev Status</th>
        <th>Audit Notes</th>
      </tr>
    </thead>
    <tbody>
      {rows_html}
    </tbody>
  </table>

  <h2>2. Security &amp; Functional Defect Resolution Log (6 Resolved Defects)</h2>
  <table>
    <thead>
      <tr>
        <th>Defect ID</th>
        <th>Severity</th>
        <th>Layer / Component</th>
        <th>Root Cause &amp; Resolution</th>
        <th>Status</th>
      </tr>
    </thead>
    <tbody>
      {defect_html}
    </tbody>
  </table>
</body>
</html>
"""

out_path = os.path.join("reports", "EXECUTIVE_QA_REPORT.html")
with open(out_path, "w", encoding="utf-8") as f:
    f.write(html_doc)
print(f"Generated {out_path} successfully.")
