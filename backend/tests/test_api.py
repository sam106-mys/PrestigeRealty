def test_health_endpoints(client):
    assert client.get("/api/health").json() == {"status": "UP"}
    assert client.get("/actuator/health").json() == {"status": "UP"}


def test_register_login_and_duplicate_email(client):
    payload = {"name": "Buyer One", "email": "buyer@example.com", "password": "Password123"}
    registered = client.post("/api/auth/register", json=payload)
    assert registered.status_code == 200
    assert registered.json()["role"] == "USER"

    logged_in = client.post("/api/auth/login", json={"email": payload["email"], "password": payload["password"]})
    assert logged_in.status_code == 200
    assert logged_in.json()["token"]

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {logged_in.json()['token']}"})
    assert me.status_code == 200
    assert me.json()["role"] == "USER"

    anonymous_me = client.get("/api/auth/me")
    assert anonymous_me.status_code == 401

    duplicate = client.post("/api/auth/register", json=payload)
    assert duplicate.status_code == 409
    assert duplicate.json()["error"] == "Email is already registered"


def test_listing_search_and_validation(client):
    response = client.get("/api/properties")
    assert response.status_code == 200
    assert response.json()["totalElements"] >= 2

    search = client.get("/api/properties/search", params={"city": "Austin", "minPrice": 100000})
    assert search.status_code == 200
    assert all(item["city"] == "Austin" for item in search.json()["content"])

    invalid_range = client.get("/api/properties/search", params={"minPrice": 1000, "maxPrice": 100})
    assert invalid_range.status_code == 400
    assert invalid_range.json()["error"] == "minPrice cannot be greater than maxPrice"


def test_admin_property_crud(client, admin_headers, property_payload):
    unauthorized = client.post("/api/properties", json=property_payload)
    assert unauthorized.status_code == 401

    user = client.post("/api/auth/register", json={"name": "Buyer", "email": "buyer2@example.com", "password": "Password123"}).json()
    user_headers = {"Authorization": f"Bearer {user['token']}"}
    forbidden = client.post("/api/properties", json=property_payload, headers=user_headers)
    assert forbidden.status_code == 403
    forbidden_dashboard = client.get("/api/admin/dashboard", headers=user_headers)
    assert forbidden_dashboard.status_code == 403

    created = client.post("/api/properties", json=property_payload, headers=admin_headers)
    assert created.status_code == 200
    created_property = created.json()
    assert created_property["title"] == property_payload["title"]

    fetched = client.get(f"/api/properties/{created_property['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["id"] == created_property["id"]

    updated_payload = {**property_payload, "title": "Updated Test Townhome", "price": 525000}
    updated = client.put(f"/api/properties/{created_property['id']}", json=updated_payload, headers=admin_headers)
    assert updated.status_code == 200
    assert updated.json()["title"] == "Updated Test Townhome"
    assert updated.json()["price"] == 525000.0

    deleted = client.delete(f"/api/properties/{created_property['id']}", headers=admin_headers)
    assert deleted.status_code == 200
    assert deleted.json() == {"deleted": True}

    missing = client.get(f"/api/properties/{created_property['id']}")
    assert missing.status_code == 404


def test_inquiries_lifecycle(client, admin_headers, property_payload):
    created = client.post("/api/properties", json=property_payload, headers=admin_headers)
    property_id = created.json()["id"]

    unauthenticated_inquiry = client.post(
        "/api/inquiries",
        json={
            "propertyId": property_id,
            "name": "Prospect",
            "email": "prospect@example.com",
            "phone": "555-0100",
            "message": "I would like to tour this property.",
        },
    )
    assert unauthenticated_inquiry.status_code == 401

    user = client.post("/api/auth/register", json={"name": "Prospect", "email": "prospect@example.com", "password": "Password123"}).json()
    user_headers = {"Authorization": f"Bearer {user['token']}"}
    inquiry = client.post(
        "/api/inquiries",
        json={
            "propertyId": property_id,
            "name": "Prospect",
            "email": "prospect@example.com",
            "phone": "555-0100",
            "message": "I would like to tour this property.",
        },
        headers=user_headers,
    )
    assert inquiry.status_code == 200
    assert inquiry.json()["status"] == "NEW"

    unauthorized_list = client.get("/api/inquiries")
    assert unauthorized_list.status_code == 401

    listed = client.get("/api/inquiries", headers=admin_headers)
    assert listed.status_code == 200
    assert listed.json()["totalElements"] == 1

    inquiry_id = inquiry.json()["id"]
    updated = client.put(f"/api/inquiries/{inquiry_id}/status", params={"status": "REPLIED"}, headers=admin_headers)
    assert updated.status_code == 200
    assert updated.json()["status"] == "REPLIED"

    invalid = client.put(f"/api/inquiries/{inquiry_id}/status", params={"status": "INVALID"}, headers=admin_headers)
    assert invalid.status_code == 422
    assert invalid.json()["error"] == "Validation failed"


def test_customer_features_require_login(client, admin_headers, property_payload):
    created = client.post("/api/properties", json=property_payload, headers=admin_headers)
    property_id = created.json()["id"]

    anonymous_save = client.post(f"/api/saved/{property_id}")
    assert anonymous_save.status_code == 401

    user = client.post("/api/auth/register", json={"name": "Customer", "email": "customer@example.com", "password": "Password123"}).json()
    user_headers = {"Authorization": f"Bearer {user['token']}"}

    saved = client.post(f"/api/saved/{property_id}", headers=user_headers)
    assert saved.status_code == 200
    assert saved.json() == {"saved": True}

    saved_list = client.get("/api/saved", headers=user_headers)
    assert saved_list.status_code == 200
    assert saved_list.json()[0]["id"] == property_id
