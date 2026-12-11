from fastapi.testclient import TestClient


class TestAuthEndpoints:
    """TDD test suite for user registration, login, and JWT protection."""

    def test_register_user_successfully(self, client: TestClient) -> None:
        response = client.post(
            "/api/auth/register",
            json={
                "name": "Bob Builder",
                "email": "bob@example.com",
                "password": "StrongPassword123!",
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["user"]["email"] == "bob@example.com"
        assert data["user"]["name"] == "Bob Builder"
        assert data["user"]["role"] == "user"
        assert "password" not in data["user"]
        assert "hashed_password" not in data["user"]
        assert data["access_token"]
        assert data["token_type"] == "bearer"

    def test_register_duplicate_email_fails(self, client: TestClient) -> None:
        payload = {
            "name": "Bob Builder",
            "email": "bob@example.com",
            "password": "StrongPassword123!",
        }
        first = client.post("/api/auth/register", json=payload)
        assert first.status_code == 201

        duplicate = client.post("/api/auth/register", json=payload)
        assert duplicate.status_code == 409
        assert "already registered" in duplicate.json()["detail"].lower()

    def test_register_cannot_escalate_role_to_admin(self, client: TestClient) -> None:
        response = client.post(
            "/api/auth/register",
            json={
                "name": "Sneaky User",
                "email": "sneaky@example.com",
                "password": "StrongPassword123!",
                "role": "admin",
            },
        )
        assert response.status_code == 201
        assert response.json()["user"]["role"] == "user"

    def test_register_invalid_payload_fails(self, client: TestClient) -> None:
        response = client.post(
            "/api/auth/register",
            json={
                "name": " ",
                "email": "not-an-email",
                "password": "123",
            },
        )
        assert response.status_code == 422

    def test_login_valid_credentials_returns_jwt(
        self, client: TestClient, regular_user
    ) -> None:
        response = client.post(
            "/api/auth/login",
            json={"email": "alice@example.com", "password": "Password123!"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["access_token"]
        assert data["token_type"] == "bearer"
        assert data["user"]["email"] == "alice@example.com"
        assert data["user"]["role"] == "user"

    def test_login_invalid_password_returns_401(
        self, client: TestClient, regular_user
    ) -> None:
        response = client.post(
            "/api/auth/login",
            json={"email": "alice@example.com", "password": "WrongPassword!"},
        )
        assert response.status_code == 401

    def test_login_unknown_email_returns_401(self, client: TestClient) -> None:
        response = client.post(
            "/api/auth/login",
            json={"email": "nobody@example.com", "password": "Password123!"},
        )
        assert response.status_code == 401

    def test_protected_endpoint_requires_valid_token(
        self, client: TestClient, regular_user
    ) -> None:
        unauth = client.get("/api/auth/me")
        assert unauth.status_code == 401

        invalid = client.get(
            "/api/auth/me", headers={"Authorization": "Bearer invalid.token.here"}
        )
        assert invalid.status_code == 401

        login = client.post(
            "/api/auth/login",
            json={"email": "alice@example.com", "password": "Password123!"},
        )
        token = login.json()["access_token"]
        valid = client.get(
            "/api/auth/me", headers={"Authorization": f"Bearer {token}"}
        )
        assert valid.status_code == 200
        assert valid.json()["email"] == "alice@example.com"
