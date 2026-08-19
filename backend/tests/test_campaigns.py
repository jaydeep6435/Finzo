def test_campaign_lifecycle(client):
    # 1. Generate Campaign (Draft)
    payload = {
        "customer_id": "C1024",
        "product": "Premium Rewards Credit Card",
        "channel": "email",
        "tone": "premium"
    }
    response = client.post("/api/campaigns/generate", json=payload)
    assert response.status_code == 201
    campaign = response.json()
    assert campaign["customer_id"] == "C1024"
    assert campaign["product"] == "Premium Rewards Credit Card"
    assert campaign["status"] == "generated"
    campaign_id = campaign["campaign_id"]
    assert campaign_id.startswith("CAMP-")

    # 2. Get Campaigns list
    list_response = client.get("/api/campaigns")
    assert list_response.status_code == 200
    campaigns = list_response.json()
    assert len(campaigns) > 0
    assert any(c["campaign_id"] == campaign_id for c in campaigns)

    # 3. Get Campaign by ID
    get_response = client.get(f"/api/campaigns/{campaign_id}")
    assert get_response.status_code == 200
    assert get_response.json()["campaign_id"] == campaign_id

    # 4. Edit Campaign (status -> edited)
    edit_payload = {
        "subject": "New Premium Rewards Subject Line",
        "message": "New Premium Rewards Message Body"
    }
    edit_response = client.put(f"/api/campaigns/{campaign_id}", json=edit_payload)
    assert edit_response.status_code == 200
    edited_camp = edit_response.json()
    assert edited_camp["subject"] == "New Premium Rewards Subject Line"
    assert edited_camp["message"] == "New Premium Rewards Message Body"
    assert edited_camp["status"] == "edited"

    # 5. Approve Campaign (status -> approved)
    approve_response = client.post(f"/api/campaigns/{campaign_id}/approve")
    assert approve_response.status_code == 200
    approved_camp = approve_response.json()
    assert approved_camp["status"] == "approved"

    # 6. Reject Campaign (status -> rejected)
    reject_response = client.post(f"/api/campaigns/{campaign_id}/reject")
    assert reject_response.status_code == 200
    rejected_camp = reject_response.json()
    assert rejected_camp["status"] == "rejected"

def test_generate_campaign_not_found(client):
    payload = {
        "customer_id": "NON_EXISTENT",
        "product": "Premium Rewards Credit Card",
        "channel": "email",
        "tone": "premium"
    }
    response = client.post("/api/campaigns/generate", json=payload)
    assert response.status_code == 404
