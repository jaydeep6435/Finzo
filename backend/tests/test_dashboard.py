def test_dashboard_summary(client):
    response = client.get("/api/dashboard/summary")
    assert response.status_code == 200
    data = response.json()
    assert "total_customers" in data
    assert "segments" in data
    assert "high_value_customers" in data
    assert "cross_sell_opportunities" in data
    assert "top_products" in data
    assert isinstance(data["top_products"], list)
    assert len(data["top_products"]) > 0
    prod = data["top_products"][0]
    assert "product" in prod
    assert "opportunities" in prod
