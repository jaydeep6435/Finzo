def test_get_all_products(client):
    response = client.get("/api/products")
    assert response.status_code == 200
    products = response.json()
    assert isinstance(products, list)
    assert len(products) > 0
    # Inspect first product
    prod = products[0]
    assert "product_id" in prod
    assert "product_name" in prod
    assert "category" in prod
    assert "short_description" in prod
    assert "cta" in prod

def test_get_product_by_id_success(client):
    response = client.get("/api/products/P001")
    assert response.status_code == 200
    prod = response.json()
    assert prod["product_id"] == "P001"
    assert prod["product_name"] == "Everyday Credit Card"
    assert prod["category"] == "Credit Card"

def test_get_product_by_id_not_found(client):
    response = client.get("/api/products/NON_EXISTENT")
    assert response.status_code == 404
    assert "detail" in response.json()
