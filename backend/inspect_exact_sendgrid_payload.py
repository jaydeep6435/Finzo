import io
import sys
import json
import re
import urllib.request

# Ensure UTF-8 stdout encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from app.config import settings
from app.services.recommendation_service import recommendation_service
from app.services.campaign_service import campaign_service
from app.services.product_asset_service import product_asset_service
from app.services.email_service import render_banking_email_html, SendGridEmailProvider
from app.services.demo_contact_service import demo_contact_service
from app.services.genai_service import genai_service

customer_id = "C18859"
product_id = "P001"
contact = demo_contact_service.get_contact(customer_id)
to_email = contact["email"]

# 1. Product Asset
asset_info = product_asset_service.get_product_asset(product_id)
image_url = product_asset_service.get_product_image_url(product_id)
landing_url = product_asset_service.get_landing_page_url(product_id)

# 2. Campaign generation
gen = genai_service.generate_marketing_message(
    customer_id=customer_id,
    customer_details={"customer_id": customer_id, "age": 30, "city": "Delhi", "occupation": "Salaried"},
    product=product_id,
    channel="email",
    tone="professional",
)

subject = gen.get("subject") or "Everyday Credit Card Offer"
headline = gen.get("headline") or subject
opening = gen.get("opening")
body = gen.get("message")
key_benefits = gen.get("key_benefits")
value_statement = gen.get("value_statement")
cta = gen.get("cta") or "Apply Now"

# 3. Render HTML
html_content = render_banking_email_html(
    subject=subject,
    headline=headline,
    opening=opening,
    body=body,
    key_benefits=key_benefits,
    value_statement=value_statement,
    cta=cta,
    image_url=image_url,
    landing_page_url=landing_url,
    product_name=asset_info["product_name"]
)

# 4. Extract exact image block from HTML
img_match = re.search(r'(<a\s+href="[^"]*".*?</a>)', html_content, re.DOTALL)
img_tag_match = re.search(r'(<img\s+[^>]*>)', html_content, re.DOTALL)
src_match = re.search(r'src="([^"]*)"', html_content)

print("=" * 70)
print("EXACT HTML IMAGE BLOCK")
print("=" * 70)
if img_match:
    print(img_match.group(1).strip())
else:
    print("No image block found!")

print("\n" + "=" * 70)
print("EXACT SRC ATTRIBUTE VALUE")
print("=" * 70)
exact_src = src_match.group(1) if src_match else "NOT FOUND"
print(f"src = '{exact_src}'")
print(f"Starts with https:// : {exact_src.startswith('https://')}")
has_extra_quotes = ('"' in exact_src) or ("'" in exact_src)
has_whitespace = (' ' in exact_src) or ('\n' in exact_src) or ('\t' in exact_src)
print(f"Has extra quotes      : {has_extra_quotes}")
print(f"Has whitespace        : {has_whitespace}")
print(f"Has localhost         : {'localhost' in exact_src or '127.0.0.1' in exact_src}")
print(f"Has assets.finzobank  : {'assets.finzobank.com' in exact_src}")
print(f"Is exact expected URL : {exact_src == 'https://res.cloudinary.com/ditubksgl/image/upload/P001_gvb0u2.png'}")

# 5. SendGrid Payload Construction Check
provider = SendGridEmailProvider()
plain_text_value = f"{body}\n\n{cta}: {landing_url or ''}" if cta else body
payload = {
    "personalizations": [
        {
            "to": [{"email": to_email}],
            "subject": subject
        }
    ],
    "from": {
        "email": provider.from_email,
        "name": provider.from_name
    },
    "content": [
        {
            "type": "text/plain",
            "value": plain_text_value
        },
        {
            "type": "text/html",
            "value": html_content
        }
    ]
}

print("\n" + "=" * 70)
print("SENDGRID REQUEST PAYLOAD STRUCTURE (WITHOUT SENDING)")
print("=" * 70)
print(f"personalizations : {payload['personalizations']}")
print(f"from             : {payload['from']}")
print(f"subject          : {payload['personalizations'][0]['subject']}")
print(f"content[0].type  : {payload['content'][0]['type']}")
print(f"content[0].value : (length {len(payload['content'][0]['value'])} chars)")
print(f"content[1].type  : {payload['content'][1]['type']}")
print(f"content[1].value : (length {len(payload['content'][1]['value'])} chars)")
print(f"HTML in SendGrid payload contains Cloudinary URL: {exact_src in payload['content'][1]['value']}")

# 6. Cloudinary Access Check
print("\n" + "=" * 70)
print("CLOUDINARY DIRECT ACCESSIBILITY & HEADER CHECK")
print("=" * 70)
req = urllib.request.Request(exact_src, headers={"User-Agent": "Mozilla/5.0 (compatible; GoogleImageProxy)"})
with urllib.request.urlopen(req) as resp:
    print(f"HTTP Status               : {resp.status}")
    print(f"Content-Type              : {resp.headers.get('Content-Type')}")
    print(f"Content-Length            : {resp.headers.get('Content-Length')} bytes")
    print(f"Access-Control-Allow-Orig : {resp.headers.get('Access-Control-Allow-Origin')}")
    print(f"Cache-Control             : {resp.headers.get('Cache-Control')}")
    print(f"Server                    : {resp.headers.get('Server')}")
    print(f"Publicly accessible       : True (No authentication, cookies or login needed)")

# 7. Cloudinary Optimized f_auto,q_auto Check
opt_url = "https://res.cloudinary.com/ditubksgl/image/upload/f_auto,q_auto/P001_gvb0u2.png"
req_opt = urllib.request.Request(opt_url, headers={"User-Agent": "Mozilla/5.0 (compatible; GoogleImageProxy)"})
with urllib.request.urlopen(req_opt) as resp_opt:
    print(f"\nOptimized URL Check       : {opt_url}")
    print(f"HTTP Status               : {resp_opt.status}")
    print(f"Content-Type              : {resp_opt.headers.get('Content-Type')}")
    print(f"Content-Length            : {resp_opt.headers.get('Content-Length')} bytes")
