from decimal import Decimal
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.database import get_db
from app.models import Customer, Recipient, Transfer
from app.schemas import TransferCreate, TransferOut
from app.fees import calculate_fee

app = FastAPI(
    title="Wiremit Transfer Service",
    version="1.0.0",
    description="Take-home practical: simple USD transfer service.",
)


@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok"}
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Database unavailable")


@app.post("/transfers", response_model=TransferOut, status_code=201)
def create_transfer(payload: TransferCreate, db: Session = Depends(get_db)):
    customer = db.get(Customer, payload.customerId)
    if customer is None:
        raise HTTPException(status_code=400, detail="Customer does not exist")

    recipient = db.get(Recipient, payload.recipientId)
    if recipient is None or recipient.customer_id != customer.id:
        raise HTTPException(status_code=400, detail="Recipient does not belong to this customer")

    amount = Decimal(payload.amount).quantize(Decimal("0.01"))
    fee = calculate_fee(amount)
    transfer = Transfer(
        customer_id=customer.id,
        recipient_id=recipient.id,
        amount=amount,
        fee=fee,
        total=amount + fee,
        status="PENDING",
    )
    db.add(transfer)
    db.commit()
    db.refresh(transfer)
    return transfer


@app.get("/transfers/{transfer_id}", response_model=TransferOut)
def get_transfer(transfer_id: int, db: Session = Depends(get_db)):
    transfer = db.get(Transfer, transfer_id)
    if transfer is None:
        raise HTTPException(status_code=404, detail="Transfer not found")
    return transfer


@app.patch("/transfers/{transfer_id}/cancel", response_model=TransferOut)
def cancel_transfer(transfer_id: int, db: Session = Depends(get_db)):
    transfer = db.get(Transfer, transfer_id)
    if transfer is None:
        raise HTTPException(status_code=404, detail="Transfer not found")
    if transfer.status != "PENDING":
        raise HTTPException(status_code=409, detail="Only PENDING transfers can be cancelled")
    transfer.status = "CANCELLED"
    db.commit()
    db.refresh(transfer)
    return transfer


@app.get("/customers/{customer_id}/transfers", response_model=list[TransferOut])
def list_customer_transfers(
    customer_id: int,
    status: str | None = Query(default=None, pattern="^(PENDING|PAID|FAILED|CANCELLED)$"),
    db: Session = Depends(get_db),
):
    if db.get(Customer, customer_id) is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    query = db.query(Transfer).filter(Transfer.customer_id == customer_id)
    if status:
        query = query.filter(Transfer.status == status)
    return query.order_by(Transfer.created_at.desc(), Transfer.id.desc()).all()
