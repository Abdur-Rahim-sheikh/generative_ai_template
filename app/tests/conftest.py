import pytest

from ..services import BillingService
from .fakes import FakeUnitOfWork


@pytest.fixture
def fake_uow() -> FakeUnitOfWork:
    return FakeUnitOfWork()


@pytest.fixture
def billing_service(fake_uow: FakeUnitOfWork) -> BillingService:
    return BillingService(uow=fake_uow)
