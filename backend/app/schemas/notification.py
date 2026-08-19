from pydantic import BaseModel, Field

class NotificationDeliveryResponse(BaseModel):
    """
    Schema for tracking and displaying campaign dispatch delivery status.
    """
    message_id: str = Field(..., description="Unique notification delivery instance identifier")
    campaign_id: str = Field(..., description="Unique campaign identifier associated with the send")
    customer_id: str = Field(..., description="Unique customer target identifier")
    channel: str = Field(..., description="Delivery communication channel used (email, sms)")
    status: str = Field(..., description="Delivery status of the message (sent, failed)")
    provider: str = Field(..., description="Underlying provider implementation used for delivery")
    sent_at: str = Field(..., description="ISO 8601 date-time timestamp when message was dispatched")
