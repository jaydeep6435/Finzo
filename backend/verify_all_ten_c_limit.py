import io
import sys
import urllib.request

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from app.services.product_asset_service import product_asset_service, PRODUCT_ASSET_MAP

print("=" * 70)
print("VERIFYING ALL 10 PRODUCTS (f_auto,q_auto,w_600,c_limit WITHOUT .png)")
print("=" * 70)

all_passed = True
for pid in sorted(PRODUCT_ASSET_MAP.keys()):
    info = product_asset_service.get_product_asset(pid)
    url = info["image_url"]
    pub_id = info["cloudinary_public_id"]
    prod_name = info["product_name"]

    # Rule checks
    starts_ok = url.startswith("https://res.cloudinary.com/ditubksgl/")
    has_f_auto = "f_auto" in url
    has_q_auto = "q_auto" in url
    has_w_600 = "w_600" in url
    has_c_limit = "c_limit" in url
    no_png = not url.endswith(".png")
    no_localhost = "localhost" not in url and "127.0.0.1" not in url
    no_assets_domain = "assets.finzobank.com" not in url
    pub_id_ok = url.endswith(f"/{pub_id}")

    rules_ok = all([starts_ok, has_f_auto, has_q_auto, has_w_600, has_c_limit, no_png, no_localhost, no_assets_domain, pub_id_ok])

    # HTTP verification
    http_status = None
    content_type = None
    content_length = None
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"})
        with urllib.request.urlopen(req) as resp:
            http_status = resp.status
            content_type = resp.headers.get("Content-Type")
            content_length = resp.headers.get("Content-Length")
    except Exception as e:
        http_status = f"ERROR: {e}"
        rules_ok = False

    status_pass = (http_status == 200 and content_type.startswith("image/"))
    if not (rules_ok and status_pass):
        all_passed = False

    print(f"[{pid}] {prod_name}")
    print(f"  URL     : {url}")
    print(f"  Rules OK: {rules_ok} | HTTP {http_status} | {content_type} | {content_length} bytes")

print("=" * 70)
print(f"ALL 10 PRODUCTS VERIFIED: {'PASS' if all_passed else 'FAIL'}")
print("=" * 70)
