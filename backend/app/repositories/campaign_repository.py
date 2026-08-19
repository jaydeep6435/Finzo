from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from app.schemas.campaign import CampaignResponse, CampaignStatus
from app.config import settings

class BaseCampaignRepository(ABC):
    @abstractmethod
    def create_campaign(self, campaign: CampaignResponse) -> CampaignResponse:
        pass

    @abstractmethod
    def get_campaign(self, campaign_id: str) -> Optional[CampaignResponse]:
        pass

    @abstractmethod
    def get_recent_campaign_for_customer(self, customer_id: str, product_id: str) -> Optional[CampaignResponse]:
        pass

    @abstractmethod
    def get_all_campaigns(self) -> List[CampaignResponse]:
        pass

    @abstractmethod
    def update_campaign(self, campaign_id: str, campaign: CampaignResponse) -> CampaignResponse:
        pass

    @abstractmethod
    def save_delivery_record(self, campaign_id: str, record: dict) -> None:
        pass

    @abstractmethod
    def get_delivery_record(self, campaign_id: str) -> Optional[dict]:
        pass

class MockCampaignRepository(BaseCampaignRepository):
    def __init__(self):
        # Class-level or singleton state might be useful so it persists across service instances.
        if not hasattr(self.__class__, "_shared_campaigns"):
            self.__class__._shared_campaigns = {}
        if not hasattr(self.__class__, "_shared_delivery_records"):
            self.__class__._shared_delivery_records = {}

    @property
    def _campaigns(self) -> Dict[str, CampaignResponse]:
        return self.__class__._shared_campaigns

    @property
    def _delivery_records(self) -> Dict[str, dict]:
        return self.__class__._shared_delivery_records

    def create_campaign(self, campaign: CampaignResponse) -> CampaignResponse:
        self._campaigns[campaign.campaign_id] = campaign
        return campaign

    def get_campaign(self, campaign_id: str) -> Optional[CampaignResponse]:
        return self._campaigns.get(campaign_id)

    def get_recent_campaign_for_customer(self, customer_id: str, product_id: str) -> Optional[CampaignResponse]:
        for camp in self._campaigns.values():
            if camp.customer_id == customer_id and camp.product == product_id:
                return camp
        return None

    def get_all_campaigns(self) -> List[CampaignResponse]:
        return list(self._campaigns.values())

    def update_campaign(self, campaign_id: str, campaign: CampaignResponse) -> CampaignResponse:
        self._campaigns[campaign_id] = campaign
        return campaign

    def save_delivery_record(self, campaign_id: str, record: dict) -> None:
        self._delivery_records[campaign_id] = record

    def get_delivery_record(self, campaign_id: str) -> Optional[dict]:
        return self._delivery_records.get(campaign_id)

class PostgresCampaignRepository(BaseCampaignRepository):
    def create_campaign(self, campaign: CampaignResponse) -> CampaignResponse:
        from app.database.connection import SessionLocal
        from app.database.models import CampaignHistoryModel
        from datetime import datetime
        db = SessionLocal()
        try:
            model = CampaignHistoryModel(
                campaign_id=campaign.campaign_id,
                customer_id=campaign.customer_id,
                product_id=campaign.product,
                channel=campaign.channel,
                tone=campaign.tone,
                subject=campaign.subject,
                message=campaign.message,
                reason=campaign.reason,
                status=campaign.status.value if hasattr(campaign.status, "value") else str(campaign.status),
                created_at=datetime.utcnow()
            )
            db.add(model)
            db.commit()
            return campaign
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def get_campaign(self, campaign_id: str) -> Optional[CampaignResponse]:
        from app.database.connection import SessionLocal
        from app.database.models import CampaignHistoryModel
        db = SessionLocal()
        try:
            model = db.query(CampaignHistoryModel).filter(CampaignHistoryModel.campaign_id == campaign_id).first()
            if not model:
                return None
            return CampaignResponse(
                campaign_id=model.campaign_id,
                customer_id=model.customer_id,
                product=model.product_id,
                product_name=model.product_id, # Can resolve if needed
                channel=model.channel,
                original_channel=getattr(model, 'original_channel', None),
                execution_channel=getattr(model, 'execution_channel', None),
                fallback_applied=getattr(model, 'fallback_applied', False),
                fallback_reason=getattr(model, 'fallback_reason', None),
                tone=model.tone or "friendly",
                subject=model.subject or "",
                message=model.message or "",
                reason=model.reason or "",
                status=CampaignStatus(model.status) if model.status in [s.value for s in CampaignStatus] else CampaignStatus.DRAFT
            )
        finally:
            db.close()

    def get_recent_campaign_for_customer(self, customer_id: str, product_id: str) -> Optional[CampaignResponse]:
        from app.database.connection import SessionLocal
        from app.database.models import CampaignHistoryModel
        db = SessionLocal()
        try:
            model = db.query(CampaignHistoryModel).filter(
                CampaignHistoryModel.customer_id == customer_id,
                CampaignHistoryModel.product_id == product_id
            ).order_by(CampaignHistoryModel.created_at.desc()).first()
            if not model:
                return None
            return CampaignResponse(
                campaign_id=model.campaign_id,
                customer_id=model.customer_id,
                product=model.product_id,
                product_name=model.product_id,
                channel=model.channel,
                original_channel=getattr(model, 'original_channel', None),
                execution_channel=getattr(model, 'execution_channel', None),
                fallback_applied=getattr(model, 'fallback_applied', False),
                fallback_reason=getattr(model, 'fallback_reason', None),
                tone=model.tone or "friendly",
                subject=model.subject or "",
                message=model.message or "",
                reason=model.reason or "",
                status=CampaignStatus(model.status) if model.status in [s.value for s in CampaignStatus] else CampaignStatus.DRAFT
            )
        finally:
            db.close()

    def get_all_campaigns(self) -> List[CampaignResponse]:
        from app.database.connection import SessionLocal
        from app.database.models import CampaignHistoryModel
        db = SessionLocal()
        try:
            models = db.query(CampaignHistoryModel).all()
            result = []
            for model in models:
                result.append(CampaignResponse(
                    campaign_id=model.campaign_id,
                    customer_id=model.customer_id,
                    product=model.product_id,
                    product_name=model.product_id,
                    channel=model.channel,
                    original_channel=getattr(model, 'original_channel', None),
                    execution_channel=getattr(model, 'execution_channel', None),
                    fallback_applied=getattr(model, 'fallback_applied', False),
                    fallback_reason=getattr(model, 'fallback_reason', None),
                    tone=model.tone or "friendly",
                    subject=model.subject or "",
                    message=model.message or "",
                    reason=model.reason or "",
                    status=CampaignStatus(model.status) if model.status in [s.value for s in CampaignStatus] else CampaignStatus.DRAFT
                ))
            return result
        finally:
            db.close()

    def update_campaign(self, campaign_id: str, campaign: CampaignResponse) -> CampaignResponse:
        from app.database.connection import SessionLocal
        from app.database.models import CampaignHistoryModel
        db = SessionLocal()
        try:
            model = db.query(CampaignHistoryModel).filter(CampaignHistoryModel.campaign_id == campaign_id).first()
            if model:
                model.subject = campaign.subject
                model.message = campaign.message
                model.status = campaign.status.value if hasattr(campaign.status, "value") else str(campaign.status)
                db.commit()
            return campaign
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def save_delivery_record(self, campaign_id: str, record: dict) -> None:
        from app.database.connection import SessionLocal
        from app.database.models import DeliveryRecordModel
        from datetime import datetime
        db = SessionLocal()
        try:
            model = DeliveryRecordModel(
                delivery_id=record.get("delivery_id", f"DEL-{campaign_id}"),
                campaign_id=campaign_id,
                customer_id=record.get("customer_id", ""),
                channel=record.get("channel", "email"),
                provider=record.get("provider", "mock"),
                message_id=record.get("message_id", ""),
                status=record.get("status", "sent"),
                sent_at=datetime.utcnow(),
                recipient=record.get("recipient"),
                error=record.get("error")
            )
            db.add(model)
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def get_delivery_record(self, campaign_id: str) -> Optional[dict]:
        from app.database.connection import SessionLocal
        from app.database.models import DeliveryRecordModel
        db = SessionLocal()
        try:
            model = db.query(DeliveryRecordModel).filter(DeliveryRecordModel.campaign_id == campaign_id).first()
            if not model:
                return None
            return {
                "campaign_id": model.campaign_id,
                "customer_id": model.customer_id,
                "channel": model.channel,
                "provider": model.provider,
                "message_id": model.message_id,
                "status": model.status,
                "sent_at": str(model.sent_at)
            }
        finally:
            db.close()

def get_campaign_repository() -> BaseCampaignRepository:
    """
    Factory function to retrieve the configured campaign repository instance.
    """
    if settings.DATABASE_SOURCE.lower() == "postgres":
        return PostgresCampaignRepository()
    return MockCampaignRepository()
