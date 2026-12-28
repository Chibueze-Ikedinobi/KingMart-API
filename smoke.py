"""Black-box checks for a locally running KingMart API; writes synthetic orders unless catalogue-only."""
import argparse
import json
from urllib.error import HTTPError
from urllib.request import Request, urlopen


def request(base, path, method="GET", body=None, headers=None):
    req = Request(base.rstrip("/") + path, data=body, method=method, headers=headers or {})
    try:
        with urlopen(req, timeout=5) as response:
            return response.status, response.read()
    except HTTPError as error:
        return error.code, error.read()


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def verify(base, catalog_only=False):
    code, data = request(base, "/health")
    check(code == 200 and json.loads(data)["ok"] is True, "Health check failed")
    code, data = request(base, "/products")
    check(code == 200 and json.loads(data) == {"Notebook": 499, "Backpack": 2999, "Pen": 125}, "Catalogue mismatch")
    if catalog_only:
        check(request(base, "/orders")[0] == 404, "Catalogue mode exposes orders")
        check(request(base, "/orders", "POST", b"Pen")[0] == 404, "Catalogue mode permits writes")
    else:
        for body, headers, expected_item in [(b'{"item":"Notebook"}', {"Content-Type": "application/json"}, "Notebook"),
                                             (b"Pen", {"Content-Type": "application/x-www-form-urlencoded"}, "Pen")]:
            code, data = request(base, "/orders", "POST", body, headers)
            check(code == 201, f"Order creation failed: {code}")
            order_id = json.loads(data)["id"]
            code, data = request(base, "/orders")
            check(code == 200 and [order_id, expected_item] in json.loads(data), "Created order missing")
        check(request(base, "/orders", "POST", b'{"item":"Banana"}', {"Content-Type": "application/json"})[0] == 400,
              "Invalid product accepted")
    code, data = request(base, "/metrics")
    check(code == 200 and b"kingmart_requests_total" in data and b"kingmart_errors_total" in data, "Metrics missing")
    print("PASS: KingMart smoke checks (" + ("catalogue-only" if catalog_only else "orders enabled") + ")")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8080")
    parser.add_argument("--catalog-only", action="store_true")
    args = parser.parse_args()
    verify(args.url, args.catalog_only)
