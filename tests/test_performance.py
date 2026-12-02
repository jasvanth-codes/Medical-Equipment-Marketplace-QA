import time
import pytest
import requests


@pytest.mark.performance
class TestPerformanceMetrics:
    def test_frontend_and_api_response_times(self, tracked_page, base_url, api_base_url):
        """Measure initial Home page load time and warm /api/products response latency."""
        t0 = time.perf_counter()
        tracked_page.goto(base_url, wait_until="domcontentloaded")
        home_load_sec = round(time.perf_counter() - t0, 3)

        t1 = time.perf_counter()
        api_res = requests.get(f"{api_base_url}/api/products", timeout=60)
        api_latency_sec = round(time.perf_counter() - t1, 3)

        print(f"\n[PERF] Home DOMContentLoaded: {home_load_sec}s | GET /api/products: {api_latency_sec}s")
        assert api_res.status_code == 200
        assert home_load_sec < 10.0, f"Slow initial frontend load: {home_load_sec}s"
