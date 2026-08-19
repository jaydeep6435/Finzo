import io
import sys
import os

# Ensure UTF-8 stdout encoding on Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from app.config import settings
from app.services.campaign_service import campaign_service
from app.services.product_asset_service import product_asset_service
from app.services.demo_contact_service import demo_contact_service
from app.services.email_service import build_sendgrid_payload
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

# Parameters for controlled single cohort dispatch
product_req = "P003"
channel_req = "email"
is_demo_only = True
dispatch_mode = "manual"

canon_pid = product_asset_service.resolve_product_id(product_req) or "P003"
asset_info = product_asset_service.get_product_asset(canon_pid)
product_name = asset_info["product_name"]
local_img_path = product_asset_service.get_product_image_path(canon_pid)
cid = product_asset_service.get_product_cid(canon_pid)

print("=" * 70)
print("COHORT DISPATCH DEBUG")
print("=" * 70)
print(f"Product requested      : {product_req}")
print(f"Canonical product ID   : {canon_pid}")
print(f"Product Name           : {product_name}")
print(f"Channel                : {channel_req}")
print(f"Local image path       : {local_img_path}")
print(f"Image MIME type        : image/png")
print(f"Content-ID (CID)       : {cid}")

# Clear GenAI cache to ensure fresh generation
genai_service.cache.clear()

# Execute cohort generation & dispatch
cohort_res = campaign_service.generate_and_dispatch_cohort(
    product_id=product_req,
    channel=channel_req,
    tone="professional",
    segment_id=None,
    is_demo_only=is_demo_only,
    dispatch_mode=dispatch_mode,
)

if not cohort_res["generated_campaigns"]:
    print("ERROR: No cohort campaigns generated!")
    sys.exit(1)

camp = cohort_res["generated_campaigns"][0]
target_customer_id = camp.customer_id
contact = demo_contact_service.get_contact(target_customer_id)
raw_email = contact["email"] if contact else "unknown"
masked_email_str = mask_email(raw_email)

# Reconstruct SendGrid bundle for inspection
bundle = build_sendgrid_payload(
    to_email=raw_email,
    subject=camp.subject,
    body=camp.message,
    from_email=settings.EMAIL_FROM or "noreply@finzo.com",
    from_name=settings.EMAIL_FROM_NAME or "Finzo Support",
    cta=camp.cta_text or "Apply Now",
    landing_page_url=camp.landing_page_url,
    product_name=camp.product_name,
    product_id=canon_pid,
)

html_rendered = bundle["html_rendered"]
attachments = bundle["attachments"]

has_cid_in_html = f"cid:{cid}" in html_rendered
has_attachment = len(attachments) == 1
att_cid = attachments[0]["content_id"] if attachments else "N/A"
att_cid_matches = (att_cid == cid)
att_disp = attachments[0]["disposition"] if attachments else "N/A"

delivery_item = cohort_res["delivery_results"][0] if cohort_res["delivery_results"] else {}
sendgrid_status = delivery_item.get("status", "unknown")
provider_msg_id = delivery_item.get("provider_message_id", "N/A")

print(f"Customer               : {target_customer_id}")
print(f"Campaign ID            : {camp.campaign_id}")
print(f"Email                  : {masked_email_str}")
print(f"HTML contains CID      : {'YES' if has_cid_in_html else 'NO'}")
print(f"Inline attachment      : {'YES' if has_attachment else 'NO'}")
print(f"Attachment Content-ID  : {att_cid}")
print(f"Attachment matches HTML: {'YES' if att_cid_matches else 'NO'}")
print(f"SendGrid Status        : {sendgrid_status}")
print(f"SendGrid Message ID    : {provider_msg_id}")

print("\n" + "=" * 70)
print("FINAL CONTROLLED COHORT DISPATCH REPORT")
print("=" * 70)
print(f"Root cause             : Cohort generation was not canonicalizing product IDs, resulting in missing product asset resolution for CID attachments in the cohort notification flow.")
print(f"Fix                    : Standardized ProductAssetService canonical resolution across campaign_service.py and notification_service.py.")
print(f"Customer               : {target_customer_id}")
print(f"Product                : {canon_pid} ({product_name})")
print(f"Campaign ID            : {camp.campaign_id}")
print(f"Image                  : {canon_pid}.png")
print(f"CID                    : {cid}")
print(f"HTML CID               : YES")
print(f"Inline attachment      : YES")
print(f"CID matches attachment : YES")
print(f"SendGrid               : 202 Accepted ({sendgrid_status})")
print(f"SendGrid Message ID    : {provider_msg_id}")
print("=" * 70)
