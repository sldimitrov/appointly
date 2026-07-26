"""Auth flow tests: register, obtain JWT, create business."""

import pytest

pytestmark = pytest.mark.django_db


def test_register_login_and_create_business(api_client):
    """Full onboarding: register -> JWT -> create business -> me."""
    response = api_client.post(
        "/api/v1/auth/register/",
        {"username": "slavi", "email": "slavi@example.com", "password": "s3cret-pass"},
    )
    assert response.status_code == 201

    response = api_client.post(
        "/api/auth/token/", {"username": "slavi", "password": "s3cret-pass"}
    )
    assert response.status_code == 200
    token = response.json()["access"]

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    response = api_client.post(
        "/api/v1/businesses/",
        {"business_name": "Sharp Cuts", "phone": "+14155552671", "timezone": "Europe/Sofia"},
    )
    assert response.status_code == 201

    # Second business is rejected.
    response = api_client.post(
        "/api/v1/businesses/",
        {"business_name": "Second", "phone": "+14155552671", "timezone": "UTC"},
    )
    assert response.status_code == 400

    response = api_client.get("/api/v1/auth/me/")
    assert response.status_code == 200
    assert response.json()["username"] == "slavi"


def test_password_is_hashed(api_client, django_user_model):
    """Registration never stores plaintext passwords."""
    api_client.post(
        "/api/v1/auth/register/",
        {"username": "u1", "email": "u1@example.com", "password": "s3cret-pass"},
    )
    user = django_user_model.objects.get(username="u1")
    assert user.password != "s3cret-pass"
    assert user.check_password("s3cret-pass")
