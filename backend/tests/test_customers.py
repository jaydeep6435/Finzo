def test_get_all_customers(client):
    response = client.get("/api/customers")
    assert response.status_code == 200
    customers = response.json()
    assert isinstance(customers, list)
    assert len(customers) > 0
    # Check fields of the first customer
    c = customers[0]
    assert "customer_id" in c
    assert "age" in c
    assert "income" in c
    assert "balance" in c
    assert "credit_score" in c
    assert "segment" in c

def test_get_customer_by_id_success(client):
    # Customer C1024 exists in mock data
    response = client.get("/api/customers/C1024")
    assert response.status_code == 200
    customer = response.json()
    assert customer["customer_id"] == "C1024"
    assert customer["segment"] == "High Value Digital"

def test_get_customer_by_id_not_found(client):
    response = client.get("/api/customers/NON_EXISTENT")
    assert response.status_code == 404
    data = response.json()
    assert "detail" in data

def test_get_customer_360_success(client):
    response = client.get("/api/customers/C1024/360")
    assert response.status_code == 200
    data = response.json()
    assert data["customer_id"] == "C1024"
    assert "profile" in data
    assert "financial" in data
    assert "behavior" in data
    assert "products" in data
    
    # Assert contract profile values
    assert data["profile"]["city"] == "Mumbai"
    assert data["profile"]["occupation"] == "Salaried"
    assert data["profile"]["tenure"] == 24
    assert data["profile"]["rfm_score"] == 8.2
    assert data["profile"]["digital_engagement"] == 78.5
    assert data["profile"]["has_raw_financials"] is True
    
    # Assert financial values (resolved)
    assert data["financial"]["balance"] == 420000.0
    assert data["financial"]["credit_score"] == 750
    assert data["products"] == ["premium_savings_account", "everyday_credit_card"]
    
    # Assert that segment and recommendations are null/empty as expected at this stage
    # Wait, in the customer 360 response, segment is mapped to customer.segment ("High Value Digital")
    assert data["segment"] == "High Value Digital"
    assert data["recommendations"] == []

def test_get_customer_360_not_found(client):
    response = client.get("/api/customers/NON_EXISTENT/360")
    assert response.status_code == 404

