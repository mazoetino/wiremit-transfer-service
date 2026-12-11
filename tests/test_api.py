from decimal import Decimal
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.database import get_db
from app.models import Base, Customer, Recipient, Transfer


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)
    db = TestingSession()
    db.add_all([
        Customer(id=1, name="Customer One", email="one@test.local"),
        Customer(id=2, name="Customer Two", email="two@test.local"),
    ])
    db.add_all([
        Recipient(id=1, customer_id=1, name="Recipient One", account_reference="R-1"),
        Recipient(id=2, customer_id=2, name="Recipient Two", account_reference="R-2"),
    ])
    db.commit()
    db.close()

    def override_get_db():
        session = TestingSession()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


def test_create_transfer_returns_fee_and_total(client):
    response = client.post("/transfers", json={"customerId": 1, "recipientId": 1, "amount": "100.00"})
    assert response.status_code == 201
    data = response.json()
    assert data["fee"] == "3.00"
    assert data["total"] == "103.00"
    assert data["status"] == "PENDING"


def test_invalid_amount_is_rejected(client):
    response = client.post("/transfers", json={"customerId": 1, "recipientId": 1, "amount": "9.99"})
    assert response.status_code == 422


def test_recipient_must_belong_to_customer(client):
    response = client.post("/transfers", json={"customerId": 1, "recipientId": 2, "amount": "20.00"})
    assert response.status_code == 400


def test_cancel_pending_transfer(client):
    created = client.post("/transfers", json={"customerId": 1, "recipientId": 1, "amount": "20.00"}).json()
    response = client.patch(f"/transfers/{created['id']}/cancel")
    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"


def test_cancelled_transfer_cannot_be_cancelled_again(client):
    created = client.post("/transfers", json={"customerId": 1, "recipientId": 1, "amount": "20.00"}).json()
    client.patch(f"/transfers/{created['id']}/cancel")
    response = client.patch(f"/transfers/{created['id']}/cancel")
    assert response.status_code == 409
