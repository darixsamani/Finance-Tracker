from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, List
from enum import Enum

class TransactionType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"

class TransactionCategory(str, Enum):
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
    username: str = Field(unique=True, min_length=3, max_length=100)
    hashed_password: str = Field()
    fullname: Optional[str] = Field(default=None, max_length=255)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    # Relationship
    transactions: List["Transaction"] = Relationship(back_populates="user")

class Transaction(SQLModel, table=True):
    __tablename__ = "transactions"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    amount: Decimal = Field(max_digits=12, decimal_places=2, gt=0)
    description: str = Field(max_length=255)
    transaction_type: TransactionType = Field(index=True)
    category: TransactionCategory = Field(index=True)
    transaction_date: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    # Foreign Key
    user_id: int = Field(foreign_key="users.id", index=True)
    
    # Relationship
    user: User = Relationship(back_populates="transactions")