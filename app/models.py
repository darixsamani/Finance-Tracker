from pydantic import EmailStr
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, List
from enum import Enum

class TransactionType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"

class TransactionCategory(str,Enum):
    # Income Categories
    SALARY = "salary"
    FREELANCE = "freelance"
    INVESTMENT = "investment"
    OTHER_INCOME = "other_income"

    # Expense Categories
    FOOD = "food"
    RENT = "rent"
    UTILITIES = "utilities"
    TRANSPORTATION = "transportation"
    HEALTHCARE = "healthcare"
    ENTERTAINMENT = "entertainment"
    SHOPPING = "shopping"
    OTHER_EXPENSE = "other_expense"

class User(SQLModel, table=True):

    __tablename__ = "users"
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, max_length=255)
    hashed_password: str = Field(unique=True)
    fullname: Optional[str] = Field(default=None, max_length = 255)
    created_at: datetime = Field(default_factory=datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=datetime.now(timezone.utc))

    # Relationship
    transactions: List["Transaction"] = Relationship(back_populates="users")

class Transaction:

    __tablname__ = "transactions"
    id: Optional[int] = Field(default=None, primary_key=True)
    amount: Optional[Decimal] = Field(max_digits=12, decimal_places=2, gt=0)
    description: str = Field(max_length=255)
    transaction_type: TransactionType = Field(index=True)
    transaction_category: TransactionCategory = Field(index=True)
    created_at: datetime = Field(default_factory=datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=datetime.now(timezone.utc))


    # Foreign Key
    user_id: int = Field(foreign_key = "users.id", index=True)
    # Relationship
    user: User = Relationship(back_populates="transactions")