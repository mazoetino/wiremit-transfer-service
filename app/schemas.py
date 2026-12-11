from datetime import datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class TransferCreate(BaseModel):
    customerId: int = Field(gt=0)
    recipientId: int = Field(gt=0)
    amount: Decimal = Field(ge=Decimal("10.00"), le=Decimal("1000.00"), max_digits=12, decimal_places=2)


class TransferOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    customer_id: int
    recipient_id: int
    amount: Decimal
    fee: Decimal
    total: Decimal
    status: Literal["PENDING", "PAID", "FAILED", "CANCELLED"]
    created_at: datetime
