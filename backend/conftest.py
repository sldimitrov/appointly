"""Project-wide pytest fixtures."""

import pytest
from rest_framework.test import APIClient

from apps.common.factories import BusinessFactory, UserFactory


@pytest.fixture
def api_client() -> APIClient:
    """Unauthenticated API client."""
    return APIClient()


@pytest.fixture
def owner(db):
    """A business owner user (no business yet)."""
    return UserFactory()


@pytest.fixture
def business(owner):
    """The owner's business."""
    return BusinessFactory(owner=owner)


@pytest.fixture
def auth_client(api_client: APIClient, owner) -> APIClient:
    """API client authenticated as the owner."""
    api_client.force_authenticate(owner)
    return api_client


@pytest.fixture
def other_business(db):
    """A second, unrelated business (tenant-isolation tests)."""
    return BusinessFactory()
