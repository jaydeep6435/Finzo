import urllib.request
from app.services.recommendation_service import recommendation_service
from app.services.product_asset_service import product_asset_service
from app.services.email_service import render_banking_email_html
from app.services.genai_service import genai_service

# 1. Customer C18859 info
customer_id = "C18859"
contract = recommendation_service.get_integration_contract(customer_id)
top_rec = contract.recommendations[0]
product_id = "P001"
product_key = top_rec.product_id.value

# 2. Resolve image URL from product_asset_service
asset_info = product_asset_service.get_product_asset(product_id)
img_url = product_asset_service.get_product_image_url(product_id)
landing_url = product_asset_service.get_landing_page_url(product_id)

print(f"Customer ID: {customer_id}")
print(f"Product: {product_id} ({asset_info['product_name']})")
print(f"Cloudinary Public ID: {asset_info['cloudinary_public_id']}")
print(f"Final Image URL: {img_url}")
print(f"Landing Page URL: {landing_url}")

# 3. Generate email copy
gen = genai_service.generate_marketing_message(
    customer_id=customer_id,
    customer_details={"customer_id": customer_id, "age": 30, "city": "Delhi", "occupation": "Salaried"},
    product=product_key,
    channel="email",
    tone="professional",
    recommendation_details={"propensity_score": top_rec.propensity_score}
)

# 4. Render Email HTML
html = render_banking_email_html(
    subject=gen.get("subject") or "Everyday Credit Card Offer",
    headline=gen.get("headline"),
    opening=gen.get("opening"),
    body=gen.get("message"),
    key_benefits=gen.get("key_benefits"),
    value_statement=gen.get("value_statement"),
    cta=gen.get("cta") or "Apply Now",
    image_url=img_url,
    landing_page_url=landing_url,
    product_name=asset_info["product_name"]
)

print(f"Email HTML contains Cloudinary URL: {img_url in html}")
print(f"Email HTML contains localhost: {'localhost' in html}")
print(f"Email HTML contains assets.finzobank.com: {'assets.finzobank.com' in html}")

# 5. HTTP GET Check
req = urllib.request.Request(img_url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req) as resp:
    status = resp.status
    content_type = resp.headers.get("Content-Type")
    content_length = resp.headers.get("Content-Length")
    print(f"HTTP Check: Status={status}, Content-Type={content_type}, Content-Length={content_length}")
