import json
import os
import re
from datetime import datetime
import pytest
import requests
from dotenv import load_dotenv
from utils.config import Config

load_dotenv()

AUTH_STATE_PATH = os.path.join(os.path.dirname(__file__), "auth_state.json")


@pytest.fixture(scope="session", autouse=True)
def warmup_render_backend():
    """Wake up Render free-tier backend once at session start so UI tests do not hit cold-start timeouts."""
    try:
        requests.get(f"{Config.API_BASE_URL}/api/products", timeout=65)
    except Exception:
        pass


@pytest.fixture(scope="session")
def base_url():
    return Config.BASE_URL


@pytest.fixture(scope="session")
def api_base_url():
    return Config.API_BASE_URL


@pytest.fixture(scope="session")
def qa_credentials():
    email = os.getenv("QA_TEST_EMAIL", "").strip()
    password = os.getenv("QA_TEST_PASSWORD", "").strip()
    if not email or not password or "YourStrongQaPassword" in password:
        pytest.skip("QA_TEST_EMAIL / QA_TEST_PASSWORD not configured in .env")
    return {"email": email, "password": password}


@pytest.fixture(scope="session")
def auth_session(api_base_url, qa_credentials):
    """Logs in once via API and returns JWT token + user payload for storageState injection."""
    res = requests.post(
        f"{api_base_url}/api/auth/login",
        json=qa_credentials,
        timeout=45,
    )
    if res.status_code != 200:
        pytest.skip(f"QA test login failed ({res.status_code}): {res.text[:150]}")
    data = res.json()
    token = data.get("token") or data.get("accessToken") or (data.get("data") or {}).get("token")
    user = data.get("user") or (data.get("data") or {}).get("user") or {}
    if not token:
        pytest.skip(f"Login succeeded but no JWT token found in response keys: {list(data.keys())}")
    return {"token": token, "user": user, "raw": data}


@pytest.fixture(scope="session")
def auth_storage_state(browser, base_url, auth_session):
    """Creates Playwright storageState (cookies + localStorage) once per session."""
    context = browser.new_context()
    page = context.new_page()
    page.goto(base_url, wait_until="domcontentloaded")

    token = auth_session["token"]
    user_json = json.dumps(auth_session["user"])

    page.evaluate(
        """([tok, usr]) => {
            localStorage.setItem('token', tok);
            localStorage.setItem('user', usr);
        }""",
        [token, user_json],
    )
    context.storage_state(path=AUTH_STATE_PATH)
    context.close()
    yield AUTH_STATE_PATH
    if os.path.exists(AUTH_STATE_PATH):
        try:
            os.remove(AUTH_STATE_PATH)
        except OSError:
            pass


@pytest.fixture
def tracked_page(page):
    """Unauthenticated Playwright page that records console errors and failed HTTP requests."""
    console_errors = []
    failed_requests = []

    page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
    page.on(
        "response",
        lambda res: failed_requests.append(f"{res.status} {res.request.method} {res.url}")
        if res.status >= 400
        else None,
    )

    page.set_default_timeout(45000)
    page.set_default_navigation_timeout(45000)
    page.console_errors = console_errors
    page.failed_requests = failed_requests
    yield page


@pytest.fixture
def authenticated_page(browser, auth_storage_state):
    """Authenticated Playwright page pre-loaded with storageState (zero UI login overhead)."""
    context = browser.new_context(storage_state=auth_storage_state)
    page = context.new_page()

    console_errors = []
    failed_requests = []

    page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
    page.on(
        "response",
        lambda res: failed_requests.append(f"{res.status} {res.request.method} {res.url}")
        if res.status >= 400
        else None,
    )

    page.set_default_timeout(45000)
    page.set_default_navigation_timeout(45000)
    page.console_errors = console_errors
    page.failed_requests = failed_requests
    yield page
    context.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Captures a full-page screenshot automatically whenever a UI test fails."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        page = (
            item.funcargs.get("authenticated_page")
            or item.funcargs.get("tracked_page")
            or item.funcargs.get("page")
        )
        if page:
            os.makedirs("screenshots", exist_ok=True)
            safe_name = re.sub(r"[^a-zA-Z0-9_-]", "_", item.nodeid)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_path = os.path.join("screenshots", f"{safe_name}_{timestamp}.png")
            try:
                page.screenshot(path=screenshot_path, full_page=True)
            except Exception:
                pass
