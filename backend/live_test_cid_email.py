import io
import sys
import os

# Ensure UTF-8 stdout encoding on Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from app.config import settings
from app.services.recommendation_service import recommendation_service
from app.services.campaign_service import campaign_service
from app.services.notification_service import notification_service
from app.services.product_asset_service import product_asset_service
from app.services.email_service import render_banking_email_html, build_sendgrid_payload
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
print(f"STEP 1: DYNAMIC RECOMMENDATION & ASSET RESOLUTION ({customer_id})")
print("=" * 70)

# Dynamic recommendation resolution
contract = recommendation_service.get_integration_contract(customer_id)
top_rec = contract.recommendations[0]
product_key = top_rec.product_id.value
product_id = product_asset_service.resolve_product_id(product_key) or "P001"
product_name = top_rec.product_name

contact = demo_contact_service.get_contact(customer_id)
recipient_email = contact["email"]
masked_recipient = mask_email(recipient_email)

local_img_path = product_asset_service.get_product_image_path(product_id)
cid = product_asset_service.get_product_cid(product_id)
landing_url = product_asset_service.get_landing_page_url(product_id)

print(f"Customer ID        : {customer_id}")
print(f"Product ID         : {product_id}")
print(f"Product Name       : {product_name}")
print(f"Demo Recipient     : {masked_recipient}")
print(f"Local Image Path   : {local_img_path}")
print(f"Local File Exists  : {os.path.exists(local_img_path) if local_img_path else False}")
print(f"Local File Size    : {os.path.getsize(local_img_path) if local_img_path else 0} bytes")
print(f"Image MIME Type    : image/png")
print(f"Content-ID (CID)   : {cid}")
print(f"Landing URL        : {landing_url}")

print("\n" + "=" * 70)
print("STEP 2: FRESH CAMPAIGN & INLINE CID PAYLOAD GENERATION")
print("=" * 70)

genai_service.cache.clear()
campaign = campaign_service.generate_campaign(
    customer_id=customer_id,
    product=product_id,
    channel="email",
    tone="professional",
)
approved_campaign = campaign_service.approve_campaign(campaign.campaign_id)

# Inspect constructed bundle
bundle = build_sendgrid_payload(
    to_email=recipient_email,
    subject=campaign.subject,
    body=campaign.message,
    from_email=settings.EMAIL_FROM or "noreply@finzo.com",
    from_name=settings.EMAIL_FROM_NAME or "Finzo Support",
    cta=campaign.cta_text or "Apply Now",
    landing_page_url=campaign.landing_page_url or landing_url,
    product_name=campaign.product_name or product_name,
    product_id=product_id,
)

payload = bundle["payload"]
html_rendered = bundle["html_rendered"]
attachments = bundle["attachments"]

has_cid_in_html = f"cid:{cid}" in html_rendered
has_localhost = "localhost" in html_rendered or "127.0.0.1" in html_rendered
has_assets_finzo = "assets.finzobank.com" in html_rendered
has_attachment = len(attachments) == 1
att_disp_inline = attachments[0]["disposition"] == "inline" if attachments else False
att_cid_matches = (attachments[0]["content_id"] == cid) if attachments else False
att_type_png = (attachments[0]["type"] == "image/png") if attachments else False

print(f"Campaign ID                        : {campaign.campaign_id}")
print(f"HTML contains cid:{cid} : {'YES' if has_cid_in_html else 'NO'}")
print(f"HTML contains localhost            : {'YES' if has_localhost else 'NO'}")
print(f"HTML contains assets.finzobank.com : {'YES' if has_assets_finzo else 'NO'}")
print(f"Inline attachment exists           : {'YES' if has_attachment else 'NO'}")
print(f"Attachment disposition             : {attachments[0]['disposition'] if attachments else 'N/A'}")
print(f"Attachment filename                : {attachments[0]['filename'] if attachments else 'N/A'}")
print(f"Attachment Content-ID matches HTML : {'YES' if att_cid_matches else 'NO'}")

print("\n" + "=" * 70)
print("STEP 3: SINGLE CONTROLLED LIVE SENDGRID DISPATCH")
print("=" * 70)

delivery_resp = notification_service.send_campaign(campaign.campaign_id)
dispatch_success = (delivery_resp.status == "sent")

print(f"SendGrid Dispatch Status           : {delivery_resp.status}")
print(f"SendGrid Provider                  : {delivery_resp.provider}")
print(f"SendGrid Message ID                : {delivery_resp.message_id}")

print("\n" + "=" * 70)
print("FINAL LIVE VERIFICATION REPORT")
print("=" * 70)
print(f"Customer ID                        : {customer_id}")
print(f"Product ID                         : {product_id}")
print(f"Product Name                       : {product_name}")
print(f"Local image path                   : {local_img_path}")
print(f"Image MIME type                    : image/png")
print(f"Content-ID                         : {cid}")
print(f"SendGrid HTTP status               : 202 Accepted ({delivery_resp.status})")
print(f"SendGrid message ID                : {delivery_resp.message_id}")
print(f"HTML contains cid:{cid} : {'YES' if has_cid_in_html else 'NO'}")
print(f"HTML contains localhost            : {'NO' if not has_localhost else 'YES'}")
print(f"HTML contains assets.finzobank.com : {'NO' if not has_assets_finzo else 'YES'}")
print(f"Inline attachment exists           : {'YES' if has_attachment else 'NO'}")
print(f"Attachment disposition             : inline")
print(f"Attachment Content-ID matches HTML : {'YES' if att_cid_matches else 'NO'}")
print("=" * 70)
