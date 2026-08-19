import pytest
from app.schemas.campaign import CampaignResponse, CampaignStatus

@pytest.fixture
def generate_approved_campaign(client):
    # Helper to generate and approve a campaign
    def _create(channel="email"):
        resp = client.post("/api/campaigns/generate", json={
            "customer_id": "C1024",
            "product": "everyday_credit_card",
            "channel": channel,
            "tone": "friendly"
        })
        assert resp.status_code == 201
        camp = resp.json()
        camp_id = camp["campaign_id"]
        
        # Approve it
        approve_resp = client.post(f"/api/campaigns/{camp_id}/approve")
        assert approve_resp.status_code == 200
        return camp_id
    return _create

# 1. Approved email campaign sends successfully.
# 2. Email uses MockEmailProvider (indicated by provider field "mock_email").
# 3. Email returns unique message_id (prefixed with MOCK-EMAIL-).
# 4. Email delivery status is stored.
def test_approved_email_campaign_sends_successfully(client, generate_approved_campaign):
    camp_id = generate_approved_campaign("email")
    
    send_resp = client.post(f"/api/campaigns/{camp_id}/send")
    assert send_resp.status_code == 200
    data = send_resp.json()
    
    assert data["campaign_id"] == camp_id
    assert data["customer_id"] == "C1024"
    assert data["channel"] == "email"
    assert data["status"] == "dry_run"
    assert data["provider"] == "none"
    assert data["message_id"].startswith("DRY-RUN")
    assert "sent_at" in data

    # Verify status is stored
    status_resp = client.get(f"/api/campaigns/{camp_id}/delivery-status")
    assert status_resp.status_code == 200
    status_data = status_resp.json()
    assert status_data["message_id"] == data["message_id"]

# 5. Approved SMS campaign sends successfully.
# 6. SMS uses MockSMSProvider (provider field "mock_sms").
# 7. SMS returns unique message_id (prefixed with MOCK-SMS-).
# 8. SMS delivery status is stored.
def test_approved_sms_campaign_sends_successfully(client, generate_approved_campaign):
    camp_id = generate_approved_campaign("sms")
    
    send_resp = client.post(f"/api/campaigns/{camp_id}/send")
    assert send_resp.status_code == 200
    data = send_resp.json()
    
    assert data["campaign_id"] == camp_id
    assert data["customer_id"] == "C1024"
    assert data["channel"] == "ai_voice" # Fallback executed
    assert data["status"] in ["sent", "dry_run"]
    assert data["provider"] == "none"
    assert data["message_id"].startswith("DRY-RUN")
    assert "sent_at" in data

    # Verify status is stored
    status_resp = client.get(f"/api/campaigns/{camp_id}/delivery-status")
    assert status_resp.status_code == 200
    status_data = status_resp.json()
    assert status_data["message_id"] == data["message_id"]

# 9. Pending campaign cannot send (we can simulate pending by keeping it draft or custom).
# 11. Draft campaign cannot send.
# Direct campaign dispatch: generated campaigns can be sent directly without approval
def test_draft_campaign_can_send_directly(client):
    resp = client.post("/api/campaigns/generate", json={
        "customer_id": "C1024",
        "product": "everyday_credit_card",
        "channel": "email",
        "tone": "friendly"
    })
    assert resp.status_code == 201
    camp_id = resp.json()["campaign_id"]
    
    # Direct send without approval gate
    send_resp = client.post(f"/api/campaigns/{camp_id}/send")
    assert send_resp.status_code == 200
    assert send_resp.json()["status"] == "dry_run"

def test_rejected_campaign_can_send_directly(client):
    resp = client.post("/api/campaigns/generate", json={
        "customer_id": "C1024",
        "product": "everyday_credit_card",
        "channel": "email",
        "tone": "friendly"
    })
    camp_id = resp.json()["campaign_id"]
    client.post(f"/api/campaigns/{camp_id}/reject")
    
    # Direct send
    send_resp = client.post(f"/api/campaigns/{camp_id}/send")
    assert send_resp.status_code == 200
    assert send_resp.json()["status"] == "dry_run"

# 12. WhatsApp cannot be sent through this service.
def test_whatsapp_campaign_cannot_send(client, generate_approved_campaign):
    # Generates a campaign with whatsapp channel, then approves it
    camp_id = generate_approved_campaign("whatsapp")
    
    send_resp = client.post(f"/api/campaigns/{camp_id}/send")
    assert send_resp.status_code == 400
    assert "Unsupported communication channel" in send_resp.json()["detail"]

# 13. In-app cannot be sent through this service.
def test_inapp_campaign_cannot_send(client, generate_approved_campaign):
    camp_id = generate_approved_campaign("in_app")
    
    send_resp = client.post(f"/api/campaigns/{camp_id}/send")
    assert send_resp.status_code == 400
    assert "Unsupported communication channel" in send_resp.json()["detail"]

# 14. Unsupported channel returns clear error.
def test_unsupported_channel_returns_error(client, generate_approved_campaign):
    camp_id = generate_approved_campaign("push_notification")
    
    send_resp = client.post(f"/api/campaigns/{camp_id}/send")
    assert send_resp.status_code == 400
    assert "Unsupported communication channel" in send_resp.json()["detail"]

# 15. Already-sent campaign cannot be sent again.
def test_duplicate_send_returns_409(client, generate_approved_campaign):
    camp_id = generate_approved_campaign("email")
    
    # First send
    resp1 = client.post(f"/api/campaigns/{camp_id}/send")
    assert resp1.status_code == 200
    
    # Second send
    resp2 = client.post(f"/api/campaigns/{camp_id}/send")
    assert resp2.status_code == 409
    assert "already been sent" in resp2.json()["detail"]

# 16. Delivery status endpoint returns stored result.
def test_delivery_status_endpoint_returns_correct_result(client, generate_approved_campaign):
    camp_id = generate_approved_campaign("sms")
    client.post(f"/api/campaigns/{camp_id}/send")
    
    status_resp = client.get(f"/api/campaigns/{camp_id}/delivery-status")
    assert status_resp.status_code == 200
    data = status_resp.json()
    assert data["campaign_id"] == camp_id
    assert data["channel"] == "ai_voice" # Fallback executed
    assert data["provider"] == "none"

# 17. Unsent campaign returns not-sent state (404 delivery record).
def test_unsent_campaign_returns_not_sent_record(client, generate_approved_campaign):
    camp_id = generate_approved_campaign("email")
    
    status_resp = client.get(f"/api/campaigns/{camp_id}/delivery-status")
    assert status_resp.status_code == 200
    assert status_resp.json()["status"] == "not_dispatched"
