def test_register_login_check_logout(client):
    email = "testuser@example.com"
    pw = "testpass123"

    # register
    r = client.post("/api/register", json={
        "first_name": "Test",
        "last_name": "User",
        "email": email,
        "phone": "555-0000",
        "password": pw,
    })
    assert r.status_code == 201

    # login
    r = client.post("/api/login", json={"email": email, "password": pw})
    assert r.status_code == 200

    # check logged in
    r = client.get("/api/check")
    assert r.status_code == 200
    assert r.json().get("logged_in") is True
    assert r.json().get("email") == email

    # logout
    r = client.post("/api/logout")
    assert r.status_code == 200
    assert r.json().get("logged_out") is True

    # check logged out
    r = client.get("/api/check")
    assert r.status_code == 200
    assert r.json().get("logged_in") is False
