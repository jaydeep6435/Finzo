import os
import pytest
from app.services.product_asset_service import product_asset_service, PRODUCT_ASSET_MAP
from app.repositories.product_repository import MockProductRepository, get_product_repository
from app.services.email_service import render_banking_email_html, MockEmailProvider, build_sendgrid_payload
from app.services.genai_service import genai_service
from app.services.campaign_service import campaign_service
from app.services.recommendation_service import recommendation_service
from app.schemas.integration_contract import GeneratedCampaign, PreferredChannelEnum

EXPECTED_CLOUDINARY_MAPPINGS = {
    "P001": "P001_gvb0u2",
    "P002": "P002_bjg2tj",
    "P003": "P003_qhlhcs",
    "P004": "P004_dp4e2l",
    "P005": "P005_s5aont",
    "P006": "P006_ltbyoj",
    "P007": "P007_zunwmx",
    "P008": "P008_qfrcc4",
    "P009": "P009_qvmqd1",
    "P010": "P010_kirvja",
}


def test_ten_product_asset_mappings():
    """Verify all 10 products P001 through P010 are mapped to their authoritative Cloudinary Public IDs."""
    for pid, expected_pub_id in EXPECTED_CLOUDINARY_MAPPINGS.items():
        info = product_asset_service.get_product_asset(pid)
        assert info is not None, f"Product {pid} must have an asset mapping"
        assert info["product_id"] == pid
        assert info["cloudinary_public_id"] == expected_pub_id
        assert info["image_url"].startswith("https://res.cloudinary.com/ditubksgl/image/upload/f_auto,q_auto,w_600,c_limit/")
        assert info["image_url"].endswith(f"/{expected_pub_id}")
        assert not info["image_url"].endswith(".png")
        assert "f_auto" in info["image_url"]
        assert "q_auto" in info["image_url"]
        assert "w_600" in info["image_url"]
        assert "c_limit" in info["image_url"]
        assert "assets.finzobank.com" not in info["image_url"]
        assert "localhost" not in info["image_url"]
        assert "file://" not in info["image_url"]
        assert info["landing_page_url"].startswith("https://")
        assert info["cta_text"] is not None


def test_ten_product_local_images_and_cid():
    """Verify all 10 products have local images, deterministic CIDs, and build valid inline SendGrid payloads."""
    for pid in sorted(EXPECTED_CLOUDINARY_MAPPINGS.keys()):
        # 1. Local path exists and is readable
        local_path = product_asset_service.get_product_image_path(pid)
        assert local_path is not None, f"Product {pid} must have a valid local image path"
        assert os.path.exists(local_path), f"Local image file {local_path} must exist"
        assert os.path.getsize(local_path) > 0, f"Local image file {local_path} must not be empty"

        # 2. Deterministic CID
        expected_cid = f"finzo-product-{pid}"
        cid = product_asset_service.get_product_cid(pid)
        assert cid == expected_cid

        # 3. SendGrid inline attachment payload builder
        info = product_asset_service.get_product_asset(pid)
        bundle = build_sendgrid_payload(
            to_email="test.customer@finzobank.com",
            subject=f"Special Offer on {info['product_name']}",
            body="Discover personalized benefits tailored to your goals.",
            from_email="noreply@finzo.com",
            from_name="Finzo Support",
            cta="Apply Now",
            landing_page_url=info["landing_page_url"],
            product_name=info["product_name"],
            product_id=pid,
        )

        payload = bundle["payload"]
        html = bundle["html_rendered"]
        attachments = bundle["attachments"]

        # Attachment assertions
        assert len(attachments) == 1
        att = attachments[0]
        assert att["disposition"] == "inline"
        assert att["content_id"] == expected_cid
        assert att["type"] == "image/png"
        assert att["filename"] == f"{pid}.png"
        assert len(att["content"]) > 100  # Base64 content exists

        # Payload attachments assertion
        assert "attachments" in payload
        assert payload["attachments"] == attachments

        # HTML assertions
        assert f'src="cid:{expected_cid}"' in html
        assert f'href="{info["landing_page_url"]}"' in html
        assert info["product_name"] in html
        assert "localhost" not in html
        assert "127.0.0.1" not in html
        assert "assets.finzobank.com" not in html
        assert "file://" not in html


def test_specific_image_resolutions():
    """Specifically test P001, P005, P007 Cloudinary image resolution."""
    # 1. P001 (Everyday Credit Card)
    p001_info = product_asset_service.get_product_asset("P001")
    assert p001_info is not None
    assert p001_info["product_name"] == "Everyday Credit Card"
    assert p001_info["cloudinary_public_id"] == "P001_gvb0u2"
    assert "https://res.cloudinary.com/ditubksgl/image/upload/f_auto,q_auto,w_600,c_limit/P001_gvb0u2" == p001_info["image_url"]
    assert "everyday-credit-card" in p001_info["landing_page_url"]

    # 2. P005 (Secure Fixed Deposit)
    p005_info = product_asset_service.get_product_asset("P005")
    assert p005_info is not None
    assert p005_info["product_name"] == "Secure Fixed Deposit"
    assert p005_info["cloudinary_public_id"] == "P005_s5aont"
    assert "https://res.cloudinary.com/ditubksgl/image/upload/f_auto,q_auto,w_600,c_limit/P005_s5aont" == p005_info["image_url"]
    assert "secure-fixed-deposit" in p005_info["landing_page_url"]

    # 3. P007 (Family Life Insurance)
    p007_info = product_asset_service.get_product_asset("P007")
    assert p007_info is not None
    assert p007_info["product_name"] == "Family Life Insurance"
    assert p007_info["cloudinary_public_id"] == "P007_zunwmx"
    assert "https://res.cloudinary.com/ditubksgl/image/upload/f_auto,q_auto,w_600,c_limit/P007_zunwmx" == p007_info["image_url"]
    assert "family-life-insurance" in p007_info["landing_page_url"]


def test_missing_product_and_missing_image_graceful_handling():
    """Verify missing product or image does not crash and handles gracefully."""
    unknown_info = product_asset_service.get_product_asset("P999")
    assert unknown_info is None

    unknown_img = product_asset_service.get_image_url("P999")
    assert unknown_img is None

    unknown_landing = product_asset_service.get_landing_page_url("P999")
    assert unknown_landing == product_asset_service.landing_base_url


def test_email_html_rendering_with_cid_and_cloudinary_clickable_image():
    """Verify email HTML renders correctly with inline cid: or public URL."""
    # 1. Test with CID
    cid_src = "cid:finzo-product-P001"
    landing_url = "https://finzo.bank/products/everyday-credit-card"

    html_cid = render_banking_email_html(
        subject="Simplify daily spending with Everyday Credit Card",
        headline="Make your daily purchases more rewarding ✨",
        opening="Make everyday transactions smoother with our Everyday Credit Card.",
        key_benefits=[
            "Everyday spending convenience",
            "Reward points on purchases",
            "Seamless digital payments"
        ],
        value_statement="A simple, rewarding way to manage your regular expenses.",
        cta="Apply Now",
        image_url=cid_src,
        landing_page_url=landing_url,
        product_name="Everyday Credit Card",
    )

    assert "<!DOCTYPE html>" in html_cid
    assert "FINZO" in html_cid
    assert cid_src in html_cid
    assert landing_url in html_cid
    assert f'<a href="{landing_url}"' in html_cid
    assert f'src="{cid_src}"' in html_cid
    assert 'width="600"' in html_cid
    assert "Make your daily purchases more rewarding" in html_cid
    assert "Everyday spending convenience" in html_cid
    assert "Apply Now &rarr;" in html_cid


def test_email_html_rendering_without_image_graceful_omit():
    """Verify email HTML without image omits the <img> tag gracefully without errors."""
    html = render_banking_email_html(
        subject="Important Banking Notice",
        headline="Special Opportunity",
        opening="Here are your personalized product options.",
        key_benefits=["Low fees", "High savings"],
        cta="Learn More",
        image_url=None,
        landing_page_url="https://finzo.bank/products/general",
        product_name="General Banking",
    )

    assert "<img" not in html
    assert "Special Opportunity" in html
    assert "https://finzo.bank/products/general" in html


def test_mock_email_provider_dispatch():
    """Verify MockEmailProvider renders HTML and attaches inline CID metadata."""
    provider = MockEmailProvider()
    res = provider.send_email(
        to_email="test.customer@finzobank.com",
        subject="Your Everyday Credit Card Offer",
        body="Enjoy rewards and benefits.",
        cta="Apply Now",
        headline="Make spending rewarding",
        opening="Hello valued customer",
        key_benefits=["Reward points", "Contactless pay"],
        value_statement="Fits your lifestyle",
        landing_page_url="https://finzo.bank/products/everyday-credit-card",
        product_name="Everyday Credit Card",
        product_id="P001",
    )

    assert res["status"] == "sent"
    assert res["channel"] == "email"
    assert "html_rendered" in res
    assert "cid:finzo-product-P001" in res["html_rendered"]
    assert len(res["attachments"]) == 1
    assert res["attachments"][0]["content_id"] == "finzo-product-P001"
    assert res["attachments"][0]["disposition"] == "inline"


def test_genai_email_campaign_has_cloudinary_assets():
    """Verify GenAI email generation includes deterministic product asset URLs."""
    res = genai_service.generate_marketing_message(
        customer_id="C18859",
        customer_details={"customer_id": "C18859", "age": 30, "city": "Delhi", "occupation": "Salaried"},
        product="everyday_credit_card",
        channel="email",
        tone="professional"
    )

    assert res["channel"] == "email"
    assert res["image_url"] is not None
    assert res["image_url"] == "https://res.cloudinary.com/ditubksgl/image/upload/f_auto,q_auto,w_600,c_limit/P001_gvb0u2"
    assert res["landing_page_url"] is not None
    assert "everyday-credit-card" in res["landing_page_url"]
    assert len(res["key_benefits"]) >= 2


def test_voice_channel_does_not_attach_email_images():
    """Verify AI Voice / Call channels do NOT attach email images."""
    res = genai_service.generate_marketing_message(
        customer_id="C12211",
        customer_details={"customer_id": "C12211", "age": 42, "city": "Mumbai", "occupation": "Professional"},
        product="family_life_insurance",
        channel="ai_voice",
        tone="professional"
    )

    assert res["channel"] == "ai_voice"
    assert "call_handoff" in res
    assert "voice_strategy" in res
    # Image URL should not be attached to voice call handoff
    assert res.get("image_url") is None


def test_cohort_email_dispatch_has_cid_attachment():
    """Verify cohort email dispatch for P003 (Quick Personal Loan) uses inline CID product image attachment."""
    from app.services.notification_service import notification_service
    from app.services.email_service import SendGridEmailProvider
    from app.config import settings

    orig_source = settings.ML_MODEL_SOURCE
    orig_demo = settings.DEMO_MODE
    settings.ML_MODEL_SOURCE = "local"
    settings.DEMO_MODE = True
    mock_provider = MockEmailProvider()
    notification_service.email_provider = mock_provider

    try:
        # Run cohort generation for P003, email, is_demo_only=True
        cohort_res = campaign_service.generate_and_dispatch_cohort(
            product_id="P003",
            channel="email",
            tone="professional",
            segment_id=None,
            is_demo_only=True,
            dispatch_mode="manual",
        )

        assert cohort_res["dispatched_count"] >= 1
        assert len(cohort_res["generated_campaigns"]) >= 1
        camp = cohort_res["generated_campaigns"][0]
        assert camp.product in ("P003", "quick_personal_loan")
        assert camp.customer_id == "C12344"

        # Verify MockEmailProvider captured CID attachment and rendered HTML
        send_res = mock_provider.send_email(
            to_email="test.cohort@finzobank.com",
            subject=camp.subject,
            body=camp.message,
            cta=camp.cta_text,
            headline=camp.subject,
            landing_page_url=camp.landing_page_url,
            product_name=camp.product_name,
            product_id="P003",
        )

        assert "cid:finzo-product-P003" in send_res["html_rendered"]
        assert len(send_res["attachments"]) == 1
        assert send_res["attachments"][0]["content_id"] == "finzo-product-P003"
        assert send_res["attachments"][0]["disposition"] == "inline"
        assert send_res["attachments"][0]["type"] == "image/png"
        assert send_res["attachments"][0]["filename"] == "P003.png"
    finally:
        settings.ML_MODEL_SOURCE = orig_source
        settings.DEMO_MODE = orig_demo
        notification_service.email_provider = SendGridEmailProvider()



