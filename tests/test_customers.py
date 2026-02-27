def test_customer_crud_flow(client):
    email = "custuser@example.com"
    pw = "custpass123"

    # register + login
    r = client.post("/api/register", json={
        "first_name": "Cust",
        "last_name": "User",
        "email": email,
        "phone": "555-1111",
        "password": pw,
    })
    assert r.status_code == 201

    r = client.post("/api/login", json={"email": email, "password": pw})
    assert r.status_code == 200

    # create customer
    r = client.post("/api/customers", json={
        "name": "TestCo",
        "email": "hello@testco.com",
        "phone": "101",
        "address": "1 Test St",
        "longitude": "0",
        "latitude": "0",
    })
    assert r.status_code == 201
    body = r.json()
    cid = body["id"]
    assert body["name"] == "TestCo"

    # get customer
    r = client.get(f"/api/customers/{cid}")
    assert r.status_code == 200
    assert r.json()["email"] == "hello@testco.com"

    # update
    r = client.put(f"/api/customers/{cid}", json={
        "name": "TestCoNew",
        "email": "hello@testco.com",
        "phone": "102",
        "address": "1 Test St",
        "longitude": "0",
        "latitude": "0",
    })
    assert r.status_code == 200
    assert r.json()["name"] == "TestCoNew"

    # list
    r = client.get("/api/customers")
    assert r.status_code == 200
    assert any(c["id"] == cid for c in r.json())

    # delete
    r = client.delete(f"/api/customers/{cid}")
    assert r.status_code == 200
    assert r.json().get("deleted") is True

    # ensure gone
    r = client.get(f"/api/customers/{cid}")
    assert r.status_code == 404
