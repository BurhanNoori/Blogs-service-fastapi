from app.auth.two_factor_service import generate_otp_code


def test_login_returns_token(client, make_user):
    make_user("burhan", password="secret123")
    response = client.post("/login/", json={"username": "burhan", "password": "secret123"})
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"


def test_login_with_wrong_password_returns_401(client, make_user):
    make_user("burhan", password="secret123")
    response = client.post("/login/", json={"username": "burhan", "password": "wrong-password"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid username or password"}


def test_protected_route_rejects_bad_token(client):
    response = client.get("/posts/", headers={"Authorization": "Bearer not-a-real-token"})
    assert response.status_code == 401


def test_otp_code_is_six_digits():
    for _ in range(100):
        code = generate_otp_code()
        assert len(code) == 6 and code.isdigit()
