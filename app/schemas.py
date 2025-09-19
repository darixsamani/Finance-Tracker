from pydantic import BaseModel, Field, field_validator
from datetime import datetime, timezone
from typing import Optional, List
from decimal import Decimal

from .models import TransactionType, TransactionCategory

class TransactionBase(BaseModel):

    amount: Decimal = Field(max_digits=12, decimal_places=2, gt=0)
    description: str = Field(max_length=255)
    transaction_type: TransactionType
    category: TransactionCategory
    transaction_date: Optional[datetime]

    @field_validator("description")
    @staticmethod
    def validate_description(cls, value) -> str:
        return value.strip()

    class Config:
        json_encoders = {Decimal: lambda v: str(v)}

class TransactionResponse(TransactionBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class TransactionUpdate(TransactionBase):
    pass

class TransactionCreate(TransactionBase):
    pass

class UserBase(BaseModel):
    email: str =  Field(..., max_digits=255)
    username: str = Field(..., min_length=3, max_length=100)
    fullname: Optional[str] = Field(default = None, max_length=255)

def UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100)

class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int

class TokenData(BaseModel):
    user_id: Optional[int] = None
    username: Optional[str] = None
    





