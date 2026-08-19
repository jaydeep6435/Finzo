from fastapi import APIRouter, HTTPException, status
from typing import List
from app.schemas.campaign import CampaignGenerateRequest, CampaignUpdateRequest, CampaignResponse
from app.services.campaign_service import campaign_service

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])

@router.post("/generate", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED, summary="Generate copy for a marketing campaign")
def generate_campaign(request: CampaignGenerateRequest):
    """
    Generate personalized copy for a campaign based on customer profile, target product, 
    channel, and tone. Currently uses a mock GenAI copy engine.
    """
    campaign = campaign_service.generate_campaign(
        customer_id=request.customer_id,
        product=request.product,
        channel=request.channel,
        tone=request.tone
    )
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID {request.customer_id} not found"
        )
    return campaign

@router.get("", response_model=List[CampaignResponse], summary="Get list of all campaigns")
def get_campaigns():
    """
    Retrieve history of all generated marketing campaigns.
    """
    return campaign_service.get_all_campaigns()

@router.get("/{campaign_id}", response_model=CampaignResponse, summary="Get details of a campaign")
def get_campaign(campaign_id: str):
    """
    Retrieve details of a specific campaign by ID.
    """
    campaign = campaign_service.get_campaign_by_id(campaign_id)
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Campaign with ID {campaign_id} not found"
        )
    return campaign

@router.put("/{campaign_id}", response_model=CampaignResponse, summary="Update campaign copy")
def update_campaign(campaign_id: str, request: CampaignUpdateRequest):
    """
    Modify subject and/or message content of a campaign. Automatically sets status to 'edited'.
    """
    campaign = campaign_service.update_campaign(
        campaign_id=campaign_id,
        subject=request.subject,
        message=request.message
    )
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Campaign with ID {campaign_id} not found"
        )
    return campaign

@router.post("/{campaign_id}/approve", response_model=CampaignResponse, summary="Approve campaign for delivery")
def approve_campaign(campaign_id: str):
    """
    Mark a campaign's state as 'approved'.
    """
    campaign = campaign_service.approve_campaign(campaign_id)
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Campaign with ID {campaign_id} not found"
        )
    return campaign

@router.post("/{campaign_id}/reject", response_model=CampaignResponse, summary="Reject campaign")
def reject_campaign(campaign_id: str):
    """
    Mark a campaign's state as 'rejected'.
    """
    campaign = campaign_service.reject_campaign(campaign_id)
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Campaign with ID {campaign_id} not found"
        )
    return campaign

from app.schemas.notification import NotificationDeliveryResponse
from app.services.notification_service import notification_service

@router.post("/{campaign_id}/send", response_model=NotificationDeliveryResponse, summary="Send approved campaign copy")
def send_campaign(campaign_id: str):
    """
    Send an approved campaign copy.
    Rejects unsent or unapproved campaigns, duplicate sends, or unsupported communication channels.
    """
    return notification_service.send_campaign(campaign_id)

@router.get("/{campaign_id}/delivery-status", response_model=NotificationDeliveryResponse, summary="Get delivery logs status")
def get_campaign_delivery_status(campaign_id: str):
    """
    Retrieve the delivery log record for a sent campaign.
    """
    return notification_service.get_delivery_status(campaign_id)

from app.schemas.campaign import CohortCampaignRequest, CohortCampaignResponse

@router.post("/dispatch-cohort", response_model=CohortCampaignResponse, summary="Generate and dispatch campaigns to customer cohort sharing segment, product, and channel")
def dispatch_cohort_campaigns(request: CohortCampaignRequest):
    """
    Find all customers who share the same segment, recommended product, and channel from ML recommendations,
    generate personalized campaigns for each, and safely dispatch them.
    """
    return campaign_service.generate_and_dispatch_cohort(
        product_id=request.product_id,
        channel=request.channel,
        tone=request.tone,
        segment_id=request.segment_id,
        segment_name=request.segment_name,
        is_demo_only=request.is_demo_only,
        dispatch_mode=request.dispatch_mode,
    )

