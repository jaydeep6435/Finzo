import uuid
from typing import List, Optional
from app.schemas.campaign import CampaignResponse, CampaignStatus
from app.services.customer_service import customer_service
from app.services.genai_service import genai_service, resolve_product_from_catalog
from app.repositories.campaign_repository import get_campaign_repository

class CampaignService:
    """
    Manages the lifecycle of marketing campaigns.
    Delegates storage operations to the configured CampaignRepository.
    Resolves product IDs to catalog names before GenAI generation.
    """
    def __init__(self):
        self.repository = get_campaign_repository()

    def generate_campaign(
        self,
        customer_id: str,
        product: str,
        channel: str,
        tone: str,
        recommendation_details: Optional[dict] = None,
    ) -> Optional[CampaignResponse]:
        # Validate customer existence
        customer = customer_service.get_customer_by_id(customer_id)
        if not customer:
            return None



        # Resolve canonical product and metadata via ProductAssetService
        from app.services.product_asset_service import product_asset_service
        canon_pid = product_asset_service.resolve_product_id(product) or product
        prod_asset = product_asset_service.get_asset_info(canon_pid) or {}

        # Resolve product name from catalog/asset service before generation
        product_catalog = resolve_product_from_catalog(canon_pid) or resolve_product_from_catalog(product)
        product_name = prod_asset.get("product_name") or (product_catalog["product_name"] if product_catalog else product)

        # Handle Email-Only Prototype Fallback
        original_channel = channel
        execution_channel = channel
        fallback_applied = False
        fallback_reason = None
        
        if channel.lower() == "sms":
            execution_channel = "ai_voice"
            fallback_applied = True
            fallback_reason = "SMS unavailable; AI Voice fallback"

        # Invoke GenAI Service for copy generation with full context
        generated_copy = genai_service.generate_marketing_message(
            customer_id=customer_id,
            customer_details=customer.model_dump(),
            product=canon_pid,
            channel=execution_channel,
            tone=tone,
            recommendation_details=recommendation_details,
        )

        campaign_id = f"CAMP-{uuid.uuid4().hex[:8].upper()}"

        campaign = CampaignResponse(
            campaign_id=campaign_id,
            customer_id=customer_id,
            product=product,
            product_name=product_name,
            channel=execution_channel,
            original_channel=original_channel,
            execution_channel=execution_channel,
            fallback_applied=fallback_applied,
            fallback_reason=fallback_reason,
            tone=tone,
            subject=generated_copy["subject"],
            message=generated_copy["message"],
            reason=generated_copy["reason"],
            image_url=generated_copy.get("image_url") or prod_asset.get("image_url"),
            landing_page_url=generated_copy.get("landing_page_url") or prod_asset.get("landing_page_url"),
            cta_text=generated_copy.get("cta_text") or generated_copy.get("cta") or prod_asset.get("cta_text"),
            call_handoff=generated_copy.get("call_handoff"),
            voice_strategy=generated_copy.get("voice_strategy"),
            status=CampaignStatus.GENERATED
        )

        # Store via repository
        return self.repository.create_campaign(campaign)

    def get_all_campaigns(self) -> List[CampaignResponse]:
        return self.repository.get_all_campaigns()

    def get_campaign_by_id(self, campaign_id: str) -> Optional[CampaignResponse]:
        return self.repository.get_campaign(campaign_id)

    def update_campaign(
        self,
        campaign_id: str,
        subject: Optional[str] = None,
        message: Optional[str] = None
    ) -> Optional[CampaignResponse]:
        campaign = self.repository.get_campaign(campaign_id)
        if not campaign:
            return None

        updated_data = campaign.model_dump()
        if subject is not None:
            updated_data["subject"] = subject
        if message is not None:
            updated_data["message"] = message

        updated_data["status"] = CampaignStatus.EDITED

        updated_campaign = CampaignResponse(**updated_data)
        return self.repository.update_campaign(campaign_id, updated_campaign)

    def approve_campaign(self, campaign_id: str) -> Optional[CampaignResponse]:
        campaign = self.repository.get_campaign(campaign_id)
        if not campaign:
            return None

        updated_data = campaign.model_dump()
        updated_data["status"] = CampaignStatus.APPROVED
        
        updated_campaign = CampaignResponse(**updated_data)
        return self.repository.update_campaign(campaign_id, updated_campaign)

    def reject_campaign(self, campaign_id: str) -> Optional[CampaignResponse]:
        campaign = self.repository.get_campaign(campaign_id)
        if not campaign:
            return None

        updated_data = campaign.model_dump()
        updated_data["status"] = CampaignStatus.REJECTED
        
        updated_campaign = CampaignResponse(**updated_data)
        return self.repository.update_campaign(campaign_id, updated_campaign)

    def generate_and_dispatch_cohort(
        self,
        product_id: str,
        channel: str,
        tone: str = "professional",
        segment_id: Optional[int] = None,
        segment_name: Optional[str] = None,
        is_demo_only: bool = True,
        dispatch_mode: str = "automated",
    ) -> dict:
        """
        Generates and dispatches campaigns to all customers who share the same 
        segment, recommended product, and channel from the ML model & Channel Engine.
        """
        from app.models.model_factory import get_ml_model
        from app.adapters.channel_adapter import channel_adapter
        from app.services.notification_service import notification_service
        from app.services.genai_service import INTERNAL_TO_CATALOG_ID, resolve_product_from_catalog
        from app.services.product_asset_service import product_asset_service
        from app.config import settings

        model = get_ml_model()
        target_customer_ids = list(settings.DEMO_ALLOWED_CUSTOMERS) if is_demo_only else [c.customer_id for c in customer_service.get_all_customers()]

        matched_campaigns = []
        delivery_results = []
        dispatched_count = 0
        failed_count = 0

        # Product normalization helper using authoritative ProductAssetService
        def canonical_product_id(pid: str) -> str:
            resolved = product_asset_service.resolve_product_id(pid)
            if resolved:
                return resolved
            norm = str(pid or "").lower().replace("-", "_").replace(" ", "_")
            if norm in INTERNAL_TO_CATALOG_ID:
                return INTERNAL_TO_CATALOG_ID[norm]
            for k, v in INTERNAL_TO_CATALOG_ID.items():
                if norm == v.lower():
                    return v
            cat = resolve_product_from_catalog(pid)
            if cat and "product_id" in cat:
                return cat["product_id"]
            return pid

        # Channel normalization helper
        def is_channel_match(req_chan: str, rec_chan: str) -> bool:
            rc = str(rec_chan or "").lower().replace("-", "_").replace(" ", "_")
            req = str(req_chan or "").lower().replace("-", "_").replace(" ", "_")
            if req in ["sms", "ai_voice", "voice"] and rc in ["sms", "ai_voice", "voice"]:
                return True
            return req == rc

        target_canon_prod = canonical_product_id(product_id)

        for cid in target_customer_ids:
            preds = model.predict({"customer_id": cid})
            if not preds:
                continue

            top_rec = preds[0]
            rec_prod_id = str(top_rec.get("product_id", ""))
            rec_cluster_id = top_rec.get("cluster_id", 0)

            # Check segment filter if provided
            if segment_id is not None and rec_cluster_id != segment_id:
                continue

            # Determine optimal channel
            rec_channel = channel_adapter.get_recommended_channel(
                customer_id=cid,
                customer_segment=rec_cluster_id,
                product_id=rec_prod_id,
            )

            rec_canon_prod = canonical_product_id(rec_prod_id)

            if rec_canon_prod == target_canon_prod and is_channel_match(channel, rec_channel):
                # Check for existing campaigns to prevent duplicates in automated mode
                existing_campaign = self.repository.get_recent_campaign_for_customer(cid, rec_canon_prod)
                if dispatch_mode == "automated" and existing_campaign and existing_campaign.status in [CampaignStatus.SENT, CampaignStatus.GENERATED, CampaignStatus.APPROVED]:
                    matched_campaigns.append(existing_campaign)
                    continue

                camp = self.generate_campaign(
                    customer_id=cid,
                    product=rec_canon_prod,
                    channel=rec_channel,
                    tone=tone,
                    recommendation_details=top_rec,
                )
                if camp:
                    # Attempt dispatch immediately
                    try:
                        delivery_resp = notification_service.send_campaign(camp.campaign_id)
                        dispatched_count += 1
                        delivery_results.append({
                            "customer_id": cid,
                            "execution_channel": delivery_resp.channel,
                            "provider": delivery_resp.provider,
                            "status": delivery_resp.status,
                            "provider_message_id": delivery_resp.message_id,
                            "campaign_id": camp.campaign_id,
                            "error": None
                        })
                        # Fetch updated campaign status
                        updated = self.get_campaign_by_id(camp.campaign_id)
                        matched_campaigns.append(updated or camp)
                    except Exception as ex:
                        failed_count += 1
                        delivery_results.append({
                            "customer_id": cid,
                            "execution_channel": camp.execution_channel or camp.channel,
                            "provider": "dograh_vobiz" if (camp.execution_channel or camp.channel) == "ai_voice" else "sendgrid",
                            "status": "failed",
                            "provider_message_id": "N/A",
                            "campaign_id": camp.campaign_id,
                            "error": str(ex)
                        })
                        matched_campaigns.append(camp)

        cohort_key = f"Segment({segment_id if segment_id is not None else 'All'})|{product_id}|{channel}"
        overall_status = "completed" if dispatched_count > 0 else ("failed" if failed_count > 0 else "no_targets")
        return {
            "cohort_key": cohort_key,
            "target_count": len(matched_campaigns),
            "generated_count": len(matched_campaigns),
            "dispatched_count": dispatched_count,
            "failed_count": failed_count,
            "generated_campaigns": matched_campaigns,
            "delivery_results": delivery_results,
            "status": overall_status,
            "message": f"Successfully generated {len(matched_campaigns)} campaigns and dispatched {dispatched_count} to cohort {cohort_key}."
        }

campaign_service = CampaignService()
