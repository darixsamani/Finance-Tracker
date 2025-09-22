from sqlmodel import Session, select
from typing import Optional, List
from datetime import datetime, timezone
from app.models import User, Transaction
from app.schemas import UserCreate, TransactionCreate, TransactionUpdate
from app.auth import get_password_hash

class UserCRUD:
    @staticmethod
    def create_user(session: Session, user_create: UserCreate) -> User:
        """Create a new user."""
        hashed_password = get_password_hash(user_create.password)
        
        db_user = User(
            email=user_create.email,
            username=user_create.username,
            fullname=user_create.fullname,
            hashed_password=hashed_password
        )
        
        session.add(db_user)
        session.commit()
        session.refresh(db_user)
        return db_user
    
    @staticmethod
    def get_user_by_email(session: Session, email: str) -> Optional[User]:
        """Get user by email."""
        statement = select(User).where(User.email == email)
        return session.exec(statement).first()
    
    @staticmethod
    def get_user_by_username(session: Session, username: str) -> Optional[User]:
        """Get user by username."""
        statement = select(User).where(User.username == username)
        return session.exec(statement).first()
    
    @staticmethod
    def get_user_by_id(session: Session, user_id: int) -> Optional[User]:
        """Get user by ID."""
        statement = select(User).where(User.id == user_id)
        return session.exec(statement).first()

class TransactionCRUD:
    @staticmethod
    def create_transaction(session: Session, transaction_create: TransactionCreate, user_id: int) -> Transaction:
        """Create a new transaction for a user."""
        db_transaction = Transaction(
            amount=transaction_create.amount,
            description=transaction_create.description,
            transaction_type=transaction_create.transaction_type,
            category=transaction_create.category,
            transaction_date=transaction_create.transaction_date or datetime.now(timezone.utc),
            user_id=user_id
        )
        
        session.add(db_transaction)
        session.commit()
        session.refresh(db_transaction)
        return db_transaction
    
    @staticmethod
    def get_user_transactions(session: Session, user_id: int, skip: int = 0, limit: int = 100) -> List[Transaction]:
        """Get all transactions for a user with pagination."""
        statement = select(Transaction).where(Transaction.user_id == user_id).offset(skip).limit(limit)
        return session.exec(statement).all()
    
    @staticmethod
    def get_transaction_by_id(session: Session, transaction_id: int, user_id: int) -> Optional[Transaction]:
        """Get a specific transaction by ID for a user."""
        statement = select(Transaction).where(
            Transaction.id == transaction_id,
            Transaction.user_id == user_id
        )
        return session.exec(statement).first()
    
    @staticmethod
    def update_transaction(
        session: Session, 
        transaction_id: int, 
        user_id: int, 
        transaction_update: TransactionUpdate
    ) -> Optional[Transaction]:
        """Update a transaction."""
        statement = select(Transaction).where(
            Transaction.id == transaction_id,
            Transaction.user_id == user_id
        )
        db_transaction = session.exec(statement).first()
        
        if not db_transaction:
            return None
        
        # Update fields
        db_transaction.amount = transaction_update.amount
        db_transaction.description = transaction_update.description
        db_transaction.transaction_type = transaction_update.transaction_type
        db_transaction.category = transaction_update.category
        if transaction_update.transaction_date:
            db_transaction.transaction_date = transaction_update.transaction_date
        db_transaction.updated_at = datetime.now(timezone.utc)
        
        session.add(db_transaction)
        session.commit()
        session.refresh(db_transaction)
        return db_transaction
    
    @staticmethod
    def delete_transaction(session: Session, transaction_id: int, user_id: int) -> bool:
        """Delete a transaction."""
        statement = select(Transaction).where(
            Transaction.id == transaction_id,
            Transaction.user_id == user_id
        )
        db_transaction = session.exec(statement).first()
        
        if not db_transaction:
            return False
        
        session.delete(db_transaction)
        session.commit()
        return True
    
    @staticmethod
    def get_transactions_by_type(session: Session, user_id: int, transaction_type: str) -> List[Transaction]:
        """Get transactions by type (income/expense) for a user."""
        statement = select(Transaction).where(
            Transaction.user_id == user_id,
            Transaction.transaction_type == transaction_type
        )
        return session.exec(statement).all()
    
    @staticmethod
    def get_transactions_by_category(session: Session, user_id: int, category: str) -> List[Transaction]:
        """Get transactions by category for a user."""
        statement = select(Transaction).where(
            Transaction.user_id == user_id,
            Transaction.category == category
        )
        return session.exec(statement).all()

# Create instances for easy access
user_crud = UserCRUD()
transaction_crud = TransactionCRUD()