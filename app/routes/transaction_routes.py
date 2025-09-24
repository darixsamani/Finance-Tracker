from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select
from typing import List, Optional
from app.database import get_session
from app.schemas import TransactionCreate, TransactionUpdate, TransactionResponse
from app.crud import transaction_crud
from app.auth import get_current_user
from app.models import User, Transaction, TransactionType, TransactionCategory

router = APIRouter(prefix="/transactions", tags=["Transactions"])

@router.post("/", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
def create_transaction(
    transaction_create: TransactionCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Create a new transaction for the current user."""
    try:
        new_transaction = transaction_crud.create_transaction(
            session=session,
            transaction_create=transaction_create,
            user_id=current_user.id
        )
        return new_transaction
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create transaction"
        )

@router.get("/", response_model=List[TransactionResponse])
def get_user_transactions(
    skip: int = Query(default=0, ge=0, description="Number of transactions to skip"),
    limit: int = Query(default=100, ge=1, le=1000, description="Maximum number of transactions to return"),
    transaction_type: Optional[TransactionType] = Query(default=None, description="Filter by transaction type"),
    category: Optional[TransactionCategory] = Query(default=None, description="Filter by category"),
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Get all transactions for the current user with optional filters."""
    
    if transaction_type and category:
        # Filter by both type and category
        statement = select(Transaction).where(
            Transaction.user_id == current_user.id,
            Transaction.transaction_type == transaction_type,
            Transaction.category == category
        ).offset(skip).limit(limit)
        transactions = session.exec(statement).all()
    elif transaction_type:
        # Filter by type only
        transactions = transaction_crud.get_transactions_by_type(
            session=session,
            user_id=current_user.id,
            transaction_type=transaction_type
        )
        transactions = transactions[skip:skip+limit]
    elif category:
        # Filter by category only
        transactions = transaction_crud.get_transactions_by_category(
            session=session,
            user_id=current_user.id,
            category=category
        )
        transactions = transactions[skip:skip+limit]
    else:
        # No filters
        transactions = transaction_crud.get_user_transactions(
            session=session,
            user_id=current_user.id,
            skip=skip,
            limit=limit
        )
    
    return transactions

@router.get("/{transaction_id}", response_model=TransactionResponse)
def get_transaction(
    transaction_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Get a specific transaction by ID."""
    transaction = transaction_crud.get_transaction_by_id(
        session=session,
        transaction_id=transaction_id,
        user_id=current_user.id
    )
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )
    
    return transaction

@router.put("/{transaction_id}", response_model=TransactionResponse)
def update_transaction(
    transaction_id: int,
    transaction_update: TransactionUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Update a specific transaction."""
    updated_transaction = transaction_crud.update_transaction(
        session=session,
        transaction_id=transaction_id,
        user_id=current_user.id,
        transaction_update=transaction_update
    )
    
    if not updated_transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )
    
    return updated_transaction

@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(
    transaction_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Delete a specific transaction."""
    success = transaction_crud.delete_transaction(
        session=session,
        transaction_id=transaction_id,
        user_id=current_user.id
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )
    
    return None

@router.get("/type/{transaction_type}", response_model=List[TransactionResponse])
def get_transactions_by_type(
    transaction_type: TransactionType,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Get all transactions of a specific type (income/expense) for the current user."""
    transactions = transaction_crud.get_transactions_by_type(
        session=session,
        user_id=current_user.id,
        transaction_type=transaction_type
    )
    return transactions

@router.get("/category/{category}", response_model=List[TransactionResponse])
def get_transactions_by_category(
    category: TransactionCategory,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Get all transactions of a specific category for the current user."""
    transactions = transaction_crud.get_transactions_by_category(
        session=session,
        user_id=current_user.id,
        category=category
    )
    return transactions