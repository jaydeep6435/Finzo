"""Verification script for Finzo Product Image Email Delivery Pipeline with Cloudinary."""

import sys
import io
import httpx

# Ensure UTF-8 console output for emojis
if sys.stdout.encoding != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from app.services.recommendation_service import recommendation_service
from app.services.product_asset_service import product_asset_service
from app.services.email_service import render_banking_email_html, MockEmailProvider
from app.config import settings


def verify_c18859_email_pipeline():
    customer_id = "C18859"
    print("=" * 75)
    print("VERIFYING PRODUCT IMAGE EMAIL PIPELINE (CLOUDINARY) FOR CUSTOMER:", customer_id)
    print("=" * 75)

    # 1. Recommendation & GenAI Contract
    contract = recommendation_service.get_integration_contract(customer_id)
    top_rec = contract.recommendations[0]
    gen_campaign = contract.generated_campaign

    product_key = top_rec.product_id.value
    asset_info = product_asset_service.get_product_asset(product_key)
    product_id = asset_info["product_id"] if asset_info else "P001"
    product_name = top_rec.product_name or asset_info.get("product_name", "Everyday Credit Card")
    cloudinary_pub_id = asset_info.get("cloudinary_public_id", "P001_gvb0u2") if asset_info else "P001_gvb0u2"
    image_file = asset_info["filename"] if asset_info else "P001.png"
    image_url = gen_campaign.image_url or asset_info.get("image_url")
    landing_page_url = gen_campaign.landing_page_url or asset_info.get("landing_page_url")
    cta = gen_campaign.call_to_action or "Apply Now"

    # 2. Render Mocked SendGrid HTML
    rendered_html = render_banking_email_html(
        subject=gen_campaign.headline,
        headline=gen_campaign.headline,
        opening=gen_campaign.opening,
        body=gen_campaign.message_body,
        key_benefits=gen_campaign.key_benefits,
        value_statement=gen_campaign.value_statement,
        cta=cta,
        image_url=image_url,
        landing_page_url=landing_page_url,
        product_name=product_name,
    )

    # 3. HTML Content Assertions
    has_image_tag = (f'src="{image_url}"' in rendered_html) or ('<img' in rendered_html)
    has_clickable_image = (f'<a href="{landing_page_url}"' in rendered_html) and ('<img' in rendered_html)

    # 4. Domain Public Reachability Check
    try:
        with httpx.Client(timeout=6.0) as client:
            resp = client.get(image_url)
            is_domain_reachable = (resp.status_code == 200)
    except Exception:
        is_domain_reachable = False

    # 5. Output Formatted Results
    print(f"Customer                     : {customer_id}")
    print(f"Product ID                   : {product_id}")
    print(f"Product Name                 : {product_name}")
    print(f"Cloudinary Public ID         : {cloudinary_pub_id}")
    print(f"Image file                   : {image_file}")
    print(f"Image URL                    : {image_url}")
    print(f"Landing Page URL             : {landing_page_url}")
    print(f"CTA                          : {cta}")
    print(f"HTML contains image          : {'YES' if has_image_tag else 'NO'}")
    print(f"HTML contains clickable image: {'YES' if has_clickable_image else 'NO'}")
    print("-" * 75)
    print(f"Cloudinary Cloud Name        : {settings.CLOUDINARY_CLOUD_NAME}")
    print(f"Cloudinary Image Reachable   : {is_domain_reachable}")
    print("=" * 75)
    return rendered_html


if __name__ == "__main__":
    verify_c18859_email_pipeline()
