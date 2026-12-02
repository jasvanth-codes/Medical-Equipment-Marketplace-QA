import pytest
import requests


@pytest.mark.api
class TestBackendAPI:
    def test_get_all_products_contract(self, api_base_url):
        """GET /api/products returns 200 and a valid list of 22 medical products."""
        res = requests.get(f"{api_base_url}/api/products", timeout=60)
        assert res.status_code == 200
        data = res.json()
        products = data if isinstance(data, list) else data.get("products", data.get("data", []))
        assert isinstance(products, list)
        assert len(products) == 22, f"Expected 22 seeded products, got {len(products)}"

        sample = products[0]
        for field in ["name", "price"]:
            assert field in sample, f"Missing '{field}' in product object: {sample.keys()}"

    def test_get_single_product_valid_and_invalid_ids(self, api_base_url):
        """GET /api/products/:id handles valid ID (200) and malformed/missing IDs (400/404)."""
        list_res = requests.get(f"{api_base_url}/api/products", timeout=60).json()
        products = list_res if isinstance(list_res, list) else list_res.get("products", list_res.get("data", []))
        valid_id = products[0]["_id"]

        ok_res = requests.get(f"{api_base_url}/api/products/{valid_id}", timeout=30)
        assert ok_res.status_code == 200

        not_found_res = requests.get(f"{api_base_url}/api/products/000000000000000000000000", timeout=30)
        assert not_found_res.status_code in (400, 404), f"Expected 400/404 for missing ID, got {not_found_res.status_code}"

        bad_id_res = requests.get(f"{api_base_url}/api/products/invalid-id-format", timeout=30)
        assert bad_id_res.status_code in (400, 404, 500)
        assert bad_id_res.status_code != 500, f"DEFECT: Malformed product ID caused unhandled HTTP 500: {bad_id_res.text[:200]}"

    def test_get_categories_and_search_endpoints(self, api_base_url):
        """Verify GET /api/categories and GET /api/search respond cleanly."""
        cat_res = requests.get(f"{api_base_url}/api/categories", timeout=30)
        assert cat_res.status_code == 200

        search_res = requests.get(f"{api_base_url}/api/search?q=Thermometer", timeout=30)
        assert search_res.status_code == 200

    def test_auth_login_and_register_validation(self, api_base_url):
        """POST /api/auth/login and /register reject empty or invalid payloads with 400/401."""
        login_empty = requests.post(f"{api_base_url}/api/auth/login", json={}, timeout=30)
        assert login_empty.status_code in (400, 401), f"Expected 400/401 on empty login, got {login_empty.status_code}"

        reg_empty = requests.post(f"{api_base_url}/api/auth/register", json={}, timeout=30)
        assert reg_empty.status_code in (400, 422), f"Expected 400/422 on empty register, got {reg_empty.status_code}"

    def test_orders_endpoints_require_authentication(self, api_base_url):
        """Verify protected order endpoints reject unauthenticated requests with 401."""
        get_orders = requests.get(f"{api_base_url}/api/orders", timeout=30)
        assert get_orders.status_code in (401, 403), f"Expected 401/403 on GET /api/orders, got {get_orders.status_code}"

        create_order = requests.post(f"{api_base_url}/api/orders", json={"orderId": "TEST-1"}, timeout=30)
        assert create_order.status_code in (401, 403), f"Expected 401/403 on POST /api/orders, got {create_order.status_code}"

    def test_product_write_endpoints_require_admin_auth(self, api_base_url):
        """Verify POST/PUT/DELETE /api/products reject unauthenticated requests with 401."""
        post_res = requests.post(f"{api_base_url}/api/products", json={"name": "Unauthorized Test"}, timeout=30)
        assert post_res.status_code in (401, 403), f"Expected 401/403 on POST /api/products, got {post_res.status_code}"

        del_res = requests.delete(f"{api_base_url}/api/products/000000000000000000000000", timeout=30)
        assert del_res.status_code in (401, 403), f"Expected 401/403 on DELETE /api/products/:id, got {del_res.status_code}"
