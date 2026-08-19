import logging
from datetime import datetime
from typing import Dict, Any, Optional
from fastapi import HTTPException, status
from app.repositories.campaign_repository import get_campaign_repository
from app.services.email_service import SendGridEmailProvider
from app.services.dograh_voice_service import dograh_voice_service
from app.schemas.notification import NotificationDeliveryResponse
from app.schemas.campaign import CampaignStatus

logger = logging.getLogger("notification_service")

class NotificationService:
    """
    Orchestration layer for executing approved campaign notification dispatches.
    Ensures security, channel validation, and prevents double dispatches.
    """
    def __init__(self):
        self.campaign_repository = get_campaign_repository()
        self.email_provider = SendGridEmailProvider()

    def send_campaign(self, campaign_id: str) -> NotificationDeliveryResponse:
        # 1. Find the campaign
        campaign = self.campaign_repository.get_campaign(campaign_id)
        if not campaign:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Campaign with ID {campaign_id} not found"
            )

        # 2. Check if already sent (conflict protection)
        existing_record = self.campaign_repository.get_delivery_record(campaign_id)
        if existing_record:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Campaign has already been sent."
            )

        channel = campaign.channel.lower() if getattr(campaign, 'execution_channel', None) is None else (campaign.execution_channel or campaign.channel).lower()
        if channel not in ["email", "ai_voice"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported communication channel '{channel}' for campaign sending. Only 'email' or 'ai_voice' is supported."
            )

        # 3. Whitelist safety enforcement & DRY_RUN check
        from app.config import settings
        from app.services.demo_contact_service import demo_contact_service
        
        if not settings.DEMO_MODE:
            # DRY RUN — use explicit dry-run path, never a fake provider response
            dry_call_id, dry_status = dograh_voice_service.initiate_call_dry_run("0000")
            delivery_response = NotificationDeliveryResponse(
                message_id=dry_call_id,
                campaign_id=campaign_id,
                customer_id=campaign.customer_id,
                channel=channel,
                status=dry_status,
                provider="none",
                sent_at=datetime.now().astimezone().isoformat()
            )
            self.campaign_repository.save_delivery_record(campaign_id, delivery_response.model_dump())
            logger.info(f"[NOTIFICATION DRY RUN] Campaign '{campaign_id}' marked as dry_run.")
            return delivery_response
            
        # If in DEMO_MODE, strictly enforce whitelist
        if not demo_contact_service.is_customer_whitelisted(campaign.customer_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Customer '{campaign.customer_id}' is not in the 8-customer demo whitelist."
            )

        # 4. Routing and sending with demo contact resolution
        contact = demo_contact_service.get_contact(campaign.customer_id)
        if not contact:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No delivery contact found for customer '{campaign.customer_id}'. Synthetic Customer 360 contacts cannot be used for delivery."
            )

        target_email = contact["email"]
        target_phone = contact["phone"]

        # Safety Check: Never dispatch to synthetic customer360 display contacts
        if target_email.startswith("test") and "@gmail.com" in target_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Synthetic Customer 360 email cannot be used for live delivery."
            )
        if target_phone.startswith("00000"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Synthetic Customer 360 phone cannot be used for live delivery."
            )

        # Verify product name is used instead of product ID before delivery
        from app.services.genai_service import genai_service, resolve_product_from_catalog
        product_catalog = resolve_product_from_catalog(campaign.product)
        if product_catalog:
            product_name = product_catalog["product_name"]
            if campaign.subject:
                campaign.subject = campaign.subject.replace(campaign.product, product_name)
            if campaign.message:
                campaign.message = campaign.message.replace(campaign.product, product_name)
        
        # Final safety check: if the product ID is STILL in the message, block it.
        if campaign.product in (campaign.message or "") or campaign.product in (campaign.subject or ""):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Safety check failed: Raw product ID '{campaign.product}' found in campaign copy."
            )
                
        # Send based on resolved execution channel (use `channel` var, not raw field which may be None)
        if channel == "ai_voice":
            voice_strategy = getattr(campaign, "voice_strategy", None)
            if not voice_strategy and getattr(campaign, "call_handoff", None):
                ch = campaign.call_handoff
                voice_strategy = {
                    "opening": ch.get("opening", ""),
                    "purpose": ch.get("purpose", ""),
                    "product_introduction": ch.get("product_introduction", ""),
                    "customer_relevance": ch.get("customer_relevance", ""),
                    "key_benefits": ch.get("key_benefits", []),
                    "talking_points": ch.get("talking_points", []),
                    "objection_handling": ch.get("objection_handling", []),
                    "closing": ch.get("closing", ""),
                    "call_to_action": ch.get("call_to_action", ""),
                    "recommended_call_period": ch.get("recommended_call_period", ""),
                    "recommended_call_time": ch.get("recommended_call_time", ""),
                }

            # If still not present (e.g. reloaded from database), resolve from GenAI
            if not voice_strategy or not voice_strategy.get("opening"):
                from app.services.customer_service import customer_service
                cust = customer_service.get_customer_by_id(campaign.customer_id)
                cust_details = cust.model_dump() if cust else {}
                fresh_gen = genai_service.generate_marketing_message(
                    customer_id=campaign.customer_id,
                    customer_details=cust_details,
                    product=campaign.product,
                    channel="ai_voice",
                    tone=campaign.tone or "professional",
                )
                voice_strategy = fresh_gen.get("voice_strategy") or {}

            context_payload = {
                "customer_name": f"Customer {campaign.customer_id}",
                "product_name": product_name if 'product_name' in locals() else campaign.product,
                "campaign_context": campaign.message,
                "cta": "Apply Now",
                "voice_strategy": voice_strategy or {}
            }
            try:
                call_id, status_val = dograh_voice_service.initiate_call(target_phone, context_payload)
            except ValueError as e:
                # Credentials not configured — raise 503 so no fake delivery record is saved
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail=f"AI Voice delivery failed: {e}"
                )
            except Exception as e:
                import urllib.error
                import json
                if isinstance(e, urllib.error.HTTPError):
                    try:
                        err_detail = e.read().decode('utf-8')
                        err_json = json.loads(err_detail)
                        detail_msg = err_json.get("detail", err_detail)
                    except Exception:
                        detail_msg = str(e)
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Dograh AI Voice Provider Error: {detail_msg}"
                    )
                raise e
            result = {
                "message_id": call_id,
                "channel": "ai_voice",
                "status": status_val,
                "provider": "dograh_vobiz"
            }
        else:
            # Email via SendGrid / Mock
            from app.services.product_asset_service import product_asset_service
            canon_pid = product_asset_service.resolve_product_id(campaign.product) or campaign.product
            prod_meta = product_asset_service.get_asset_info(canon_pid) or {}
            
            resolved_image_url = getattr(campaign, "image_url", None) or prod_meta.get("image_url")
            resolved_landing_url = getattr(campaign, "landing_page_url", None) or prod_meta.get("landing_page_url")
            resolved_cta = getattr(campaign, "cta_text", None) or prod_meta.get("cta_text") or "Apply Now"
            resolved_prod_name = prod_meta.get("product_name") or getattr(campaign, "product_name", None) or campaign.product
            resolved_prod_id = prod_meta.get("product_id") or canon_pid

            try:
                result = self.email_provider.send_email(
                    to_email=target_email,
                    subject=campaign.subject,
                    body=campaign.message,
                    cta=resolved_cta,
                    headline=campaign.subject,
                    image_url=resolved_image_url,
                    landing_page_url=resolved_landing_url,
                    product_name=resolved_prod_name,
                    product_id=resolved_prod_id,
                )
            except TypeError:
                # Backward compatibility for legacy test lambdas expecting (to_email, subject, body, cta)
                result = self.email_provider.send_email(
                    target_email,
                    campaign.subject,
                    campaign.message,
                    resolved_cta
                )

        # 5. Build delivery record response
        delivery_response = NotificationDeliveryResponse(
            message_id=result["message_id"],
            campaign_id=campaign_id,
            customer_id=campaign.customer_id,
            channel=result["channel"],
            status=result["status"],
            provider=result["provider"],
            sent_at=datetime.now().astimezone().isoformat()
        )

        # 6. Save delivery log
        self.campaign_repository.save_delivery_record(campaign_id, delivery_response.model_dump())

        logger.info(
            f"[NOTIFICATION SUCCESS] Dispatched campaign '{campaign_id}' via '{channel}' | Msg ID: '{result['message_id']}'"
        )
        return delivery_response

    def get_delivery_status(self, campaign_id: str) -> NotificationDeliveryResponse:
        # Check if campaign exists
        campaign = self.campaign_repository.get_campaign(campaign_id)
        if not campaign:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Campaign with ID {campaign_id} not found"
            )

        # Check if there is a record
        record = self.campaign_repository.get_delivery_record(campaign_id)
        if not record:
            return NotificationDeliveryResponse(
                message_id="N/A",
                campaign_id=campaign.campaign_id,
                customer_id=campaign.customer_id,
                channel=campaign.channel if hasattr(campaign, "channel") else "unknown",
                status="not_dispatched",
                provider="none",
                sent_at="Not Available"
            )

        return NotificationDeliveryResponse(**record)

# Instantiate singleton service instance
notification_service = NotificationService()
