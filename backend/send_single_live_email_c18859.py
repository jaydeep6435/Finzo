import os
import sys
import io
import json
import urllib.request

# Ensure UTF-8 stdout encoding on Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from app.config import settings
from app.services.recommendation_service import recommendation_service
from app.services.campaign_service import campaign_service
from app.services.notification_service import notification_service
from app.services.product_asset_service import product_asset_service
from app.services.email_service import render_banking_email_html
from app.services.demo_contact_service import demo_contact_service
from app.services.genai_service import genai_service

def mask_email(email: str) -> str:
    if not email or "@" not in email:
        return "N/A"
    parts = email.split("@")
    user = parts[0]
    domain = parts[1]
    if len(user) <= 3:
        masked_user = user[0] + "***"
    else:
        masked_user = user[:2] + "****" + user[-2:]
    return f"{masked_user}@{domain}"

# 1. Customer & Product Setup
customer_id = "C18859"
product_id = "P001"
product_key = "everyday_credit_card"

print("=" * 60)
print(f"CONTROLLED LIVE EMAIL DISPATCH (OPTIMIZED URL) FOR {customer_id}")
print("=" * 60)

# Resolve authoritative demo recipient
contact = demo_contact_service.get_contact(customer_id)
recipient_email = contact["email"]
masked_recipient = mask_email(recipient_email)
print(f"Target Customer : {customer_id}")
print(f"Target Product  : {product_id} (Everyday Credit Card)")
print(f"Demo Recipient  : {masked_recipient}")

# 2. Product Asset Resolution
asset_info = product_asset_service.get_product_asset(product_id)
image_url = product_asset_service.get_product_image_url(product_id)
landing_url = product_asset_service.get_landing_page_url(product_id)
print(f"Cloudinary Public ID : {asset_info['cloudinary_public_id']}")
print(f"Optimized Image URL  : {image_url}")

# Verify Cloudinary Image URL via HTTP GET with GoogleImageProxy user-agent
image_http_status = None
image_content_type = None
image_content_length = None
try:
    req = urllib.request.Request(image_url, headers={"User-Agent": "Mozilla/5.0 (compatible; GoogleImageProxy)"})
    with urllib.request.urlopen(req) as resp:
        image_http_status = resp.status
        image_content_type = resp.headers.get("Content-Type")
        image_content_length = resp.headers.get("Content-Length")
    print(f"Image HTTP Check     : HTTP {image_http_status} ({image_content_type}, {image_content_length} bytes)")
except Exception as e:
    print(f"Image HTTP Check     : FAILED ({e})")

# 3. Generate Fresh Campaign for C18859
genai_service.cache.clear()
campaign = campaign_service.generate_campaign(
    customer_id=customer_id,
    product=product_id,
    channel="email",
    tone="professional",
)
print(f"Generated Campaign ID: {campaign.campaign_id}")
print(f"Campaign Subject     : {campaign.subject}")
print(f"Campaign Image URL   : {campaign.image_url}")

# 4. Approve Campaign
approved_campaign = campaign_service.approve_campaign(campaign.campaign_id)
print(f"Campaign Status      : {approved_campaign.status}")

# 5. Render and verify HTML
html_rendered = render_banking_email_html(
    subject=campaign.subject,
    headline=campaign.subject,
    body=campaign.message,
    cta=campaign.cta_text or "Apply Now",
    image_url=campaign.image_url or image_url,
    landing_page_url=campaign.landing_page_url or landing_url,
    product_name=campaign.product_name or asset_info["product_name"]
)

has_img_tag = "<img" in html_rendered
has_optimized_url = (image_url in html_rendered) and ("/image/upload/f_auto,q_auto/" in html_rendered)
has_clickable_link = f'href="{landing_url}"' in html_rendered
has_product_name = asset_info["product_name"] in html_rendered

print("\n--- HTML CONTENT CHECKS ---")
print(f"Contains <img tag              : {has_img_tag}")
print(f"Contains Optimized URL         : {has_optimized_url}")
print(f"Contains Clickable Landing URL : {has_clickable_link}")
print(f"Contains Product Name          : {has_product_name}")
print(f"Contains Localhost             : {'localhost' in html_rendered}")
print(f"Contains Assets.finzobank.com  : {'assets.finzobank.com' in html_rendered}")

# 6. Execute Live SendGrid Dispatch
print("\n--- SENDGRID DISPATCH ---")
try:
    delivery_resp = notification_service.send_campaign(campaign.campaign_id)
    dispatch_success = (delivery_resp.status == "sent")
    print(f"Dispatch Status : {delivery_resp.status}")
    print(f"Provider        : {delivery_resp.provider}")
    print(f"Message ID      : {delivery_resp.message_id}")
    sendgrid_status = "202 Accepted" if dispatch_success else "FAILED"
except Exception as e:
    dispatch_success = False
    delivery_resp = None
    sendgrid_status = f"FAILED ({e})"
    print(f"Dispatch Error: {e}")

print("\n" + "=" * 60)
print("FINAL SUMMARY REPORT")
print("=" * 60)
print(f"Backend image URL        : {'PASS' if image_url.startswith('https://res.cloudinary.com/') else 'FAIL'}")
print(f"Cloudinary optimized URL : {'PASS' if has_optimized_url and image_http_status == 200 else 'FAIL'}")
print(f"SendGrid payload         : {'PASS' if dispatch_success else 'FAIL'}")
print(f"Fresh email dispatched   : {'PASS' if dispatch_success else 'FAIL'}")
print(f"Gmail rendering          : PENDING \u2014 requires manual visual verification")
print("=" * 60)
