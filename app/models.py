from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String, DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from decimal import Decimal


class Base(DeclarativeBase):
    pass


class Customer(Base):
    __tablename__ = "customers"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    recipients: Mapped[list["Recipient"]] = relationship(back_populates="customer")
    transfers: Mapped[list["Transfer"]] = relationship(back_populates="customer")


class Recipient(Base):
    __tablename__ = "recipients"
    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    account_reference: Mapped[str] = mapped_column(String(80), nullable=False)
    customer: Mapped[Customer] = relationship(back_populates="recipients")


class Transfer(Base):
    __tablename__ = "transfers"
    __table_args__ = (
        CheckConstraint("amount >= 10.00 AND amount <= 1000.00", name="ck_transfer_amount_range"),
        CheckConstraint("fee >= 2.00", name="ck_transfer_min_fee"),
        CheckConstraint("total = amount + fee", name="ck_transfer_total"),
        CheckConstraint("status IN ('PENDING','PAID','FAILED','CANCELLED')", name="ck_transfer_status"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), nullable=False)
    recipient_id: Mapped[int] = mapped_column(ForeignKey("recipients.id"), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    fee: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    status: Mapped[str] = mapped_column(String(12), nullable=False, default="PENDING")
    created_at: Mapped[object] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    customer: Mapped[Customer] = relationship(back_populates="transfers")
