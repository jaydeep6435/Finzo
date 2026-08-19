def test_get_recommendations_success(client):
    response = client.get("/api/customers/C1078/recommendations")
    assert response.status_code == 200
    data = response.json()
    assert data["customer_id"] == "C1078"
    assert "recommendations" in data
    assert isinstance(data["recommendations"], list)
    assert len(data["recommendations"]) > 0
    # First recommendation fields
    rec = data["recommendations"][0]
    assert "product" in rec
    assert "probability" in rec
    assert "rank" in rec

def test_get_recommendations_not_found(client):
    response = client.get("/api/customers/NON_EXISTENT/recommendations")
    assert response.status_code == 404

def test_get_explanation_success(client):
    response = client.get("/api/customers/C1078/recommendations/explanation")
    assert response.status_code == 200
    data = response.json()
    assert data["customer_id"] == "C1078"
    assert "product" in data
    assert "score" in data
    assert "key_factors" in data
    assert isinstance(data["key_factors"], list)
    assert len(data["key_factors"]) > 0

def test_get_explanation_not_found(client):
    response = client.get("/api/customers/NON_EXISTENT/recommendations/explanation")
    assert response.status_code == 404
