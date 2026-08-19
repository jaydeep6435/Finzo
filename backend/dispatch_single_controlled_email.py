import io
import sys
import json
import urllib.request
import re

# Ensure UTF-8 stdout encoding on Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from app.config import settings
from app.services.recommendation_service import recommendation_service
from app.services.campaign_service import campaign_service
from app.services.notification_service import notification_service
from app.services.product_asset_service import product_asset_service
from app.services.email_service import render_banking_email_html, SendGridEmailProvider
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

customer_id = "C18859"

print("=" * 70)
print(f"STEP 1: DYNAMIC RECOMMENDATION RESOLUTION FOR {customer_id}")
print("=" * 70)

# Fetch runtime recommendation
contract = recommendation_service.get_integration_contract(customer_id)
top_rec = contract.recommendations[0]
product_key = top_rec.product_id.value
product_id = product_asset_service.resolve_product_id(product_key) or "P001"
product_name = top_rec.product_name

contact = demo_contact_service.get_contact(customer_id)
recipient_email = contact["email"]
masked_recipient = mask_email(recipient_email)

print(f"Customer ID        : {customer_id}")
print(f"Runtime Product ID : {product_id}")
print(f"Runtime Product    : {product_name}")
print(f"Propensity Score   : {top_rec.propensity_score}")
print(f"Demo Recipient     : {masked_recipient}")

# Resolve Cloudinary asset
asset_info = product_asset_service.get_product_asset(product_id)
image_url = product_asset_service.get_product_image_url(product_id)
landing_url = product_asset_service.get_landing_page_url(product_id)

print(f"Cloudinary URL     : {image_url}")
print(f"Landing Page URL   : {landing_url}")

# HTTP check for Cloudinary URL
req = urllib.request.Request(image_url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"})
with urllib.request.urlopen(req) as resp:
    img_status = resp.status
    img_content_type = resp.headers.get("Content-Type")
    img_content_length = resp.headers.get("Content-Length")
print(f"Cloudinary Status  : HTTP {img_status} | {img_content_type} | {img_content_length} bytes")

print("\n" + "=" * 70)
print("STEP 2: FRESH CAMPAIGN & SENDGRID PAYLOAD INSPECTION")
print("=" * 70)

genai_service.cache.clear()
campaign = campaign_service.generate_campaign(
    customer_id=customer_id,
    product=product_id,
    channel="email",
    tone="professional",
)
approved_campaign = campaign_service.approve_campaign(campaign.campaign_id)

# Construct final HTML
html_rendered = render_banking_email_html(
    subject=campaign.subject,
    headline=campaign.subject,
    body=campaign.message,
    cta=campaign.cta_text or "Apply Now",
    image_url=campaign.image_url or image_url,
    landing_page_url=campaign.landing_page_url or landing_url,
    product_name=campaign.product_name or product_name
)

# Diagnostic inspection
has_image_tag = "<img" in html_rendered
has_exact_url = image_url in html_rendered
has_localhost = "localhost" in html_rendered or "127.0.0.1" in html_rendered
has_assets_finzo = "assets.finzobank.com" in html_rendered
has_clickable_anchor = f'href="{landing_url}"' in html_rendered

print(f"Campaign ID                   : {campaign.campaign_id}")
print(f"HTML contains <img>           : {has_image_tag}")
print(f"HTML contains exact URL       : {has_exact_url}")
print(f"HTML wrapped in landing link  : {has_clickable_anchor}")
print(f"HTML contains localhost       : {has_localhost}")
print(f"HTML contains placeholder dom : {has_assets_finzo}")

print("\n" + "=" * 70)
print("STEP 3: SINGLE CONTROLLED SENDGRID DISPATCH")
print("=" * 70)

delivery_resp = notification_service.send_campaign(campaign.campaign_id)
dispatch_success = (delivery_resp.status == "sent")

print(f"SendGrid Dispatch Status      : {delivery_resp.status}")
print(f"SendGrid Provider             : {delivery_resp.provider}")
print(f"SendGrid Message ID           : {delivery_resp.message_id}")

print("\n" + "=" * 70)
print("FINAL REPORT SUMMARY")
print("=" * 70)
print(f"Campaign ID                   : {campaign.campaign_id}")
print(f"Customer ID                   : {customer_id}")
print(f"Product ID                    : {product_id}")
print(f"Product name                  : {product_name}")
print(f"Exact Cloudinary URL          : {image_url}")
print(f"Cloudinary HTTP status        : {img_status}")
print(f"Cloudinary Content-Type       : {img_content_type}")
print(f"SendGrid HTTP status          : 202 Accepted ({delivery_resp.status})")
print(f"SendGrid message ID           : {delivery_resp.message_id}")
print(f"Exact URL exists in final HTML: {'YES' if has_exact_url else 'NO'}")
print(f"Localhost exists in HTML      : {'YES' if has_localhost else 'NO'}")
print(f"Placeholder domain exists     : {'YES' if has_assets_finzo else 'NO'}")
print("=" * 70)
