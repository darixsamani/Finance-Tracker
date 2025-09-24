from fastapi import APIRouter, Depends, Query
from sqlmodel import Session, select, func
from typing import List, Optional
from datetime import datetime, date
from decimal import Decimal
from app.database import get_session
from app.auth import get_current_user
from app.models import User, Transaction, TransactionType, TransactionCategory
from app.schemas import MonthlySummary, CategorySummary, FinancialSummary

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("/summary", response_model=FinancialSummary)
def get_financial_summary(
    start_date: Optional[date] = Query(default=None, description="Start date for the summary"),
    end_date: Optional[date] = Query(default=None, description="End date for the summary"),
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Get overall financial summary for the current user."""
    
    # Base query
    query = select(Transaction).where(Transaction.user_id == current_user.id)
    
    # Apply date filters if provided
    if start_date:
        query = query.where(Transaction.transaction_date >= start_date)
    if end_date:
        query = query.where(Transaction.transaction_date <= end_date)
    
    transactions = session.exec(query).all()
    
    total_income = sum(t.amount for t in transactions if t.transaction_type == TransactionType.INCOME)
    total_expense = sum(t.amount for t in transactions if t.transaction_type == TransactionType.EXPENSE)
    
    income_count = len([t for t in transactions if t.transaction_type == TransactionType.INCOME])
    expense_count = len([t for t in transactions if t.transaction_type == TransactionType.EXPENSE])
    
    return FinancialSummary(
        total_income=total_income,
        total_expense=total_expense,
        net_amount=total_income - total_expense,
        income_transactions=income_count,
        expense_transactions=expense_count,
        total_transactions=len(transactions)
    )

@router.get("/monthly", response_model=List[MonthlySummary])
def get_monthly_report(
    year: Optional[int] = Query(default=None, description="Year for the report"),
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Get monthly financial summary for the current user."""
    
    query = select(Transaction).where(Transaction.user_id == current_user.id)
    
    if year:
        query = query.where(func.extract('year', Transaction.transaction_date) == year)
    
    transactions = session.exec(query).all()
    
    # Group transactions by month and year
    monthly_data = {}
    
    for transaction in transactions:
        if transaction.transaction_date:
            month_key = f"{transaction.transaction_date.year}-{transaction.transaction_date.month:02d}"
            
            if month_key not in monthly_data:
                monthly_data[month_key] = {
                    'year': transaction.transaction_date.year,
                    'month': transaction.transaction_date.strftime('%B'),
                    'income': Decimal('0'),
                    'expense': Decimal('0'),
                    'count': 0
                }
            
            if transaction.transaction_type == TransactionType.INCOME:
                monthly_data[month_key]['income'] += transaction.amount
            else:
                monthly_data[month_key]['expense'] += transaction.amount
            
            monthly_data[month_key]['count'] += 1
    
    # Convert to response format
    monthly_summaries = []
    for month_data in monthly_data.values():
        monthly_summaries.append(MonthlySummary(
            month=month_data['month'],
            year=month_data['year'],
            total_income=month_data['income'],
            total_expense=month_data['expense'],
            net_amount=month_data['income'] - month_data['expense'],
            transaction_count=month_data['count']
        ))
    
    # Sort by year and month
    monthly_summaries.sort(key=lambda x: (x.year, datetime.strptime(x.month, '%B').month))
    
    return monthly_summaries

@router.get("/category", response_model=List[CategorySummary])
def get_category_report(
    transaction_type: Optional[TransactionType] = Query(default=None, description="Filter by transaction type"),
    start_date: Optional[date] = Query(default=None, description="Start date for the report"),
    end_date: Optional[date] = Query(default=None, description="End date for the report"),
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Get expense/income breakdown by category for the current user."""
    
    query = select(Transaction).where(Transaction.user_id == current_user.id)
    
    # Apply filters
    if transaction_type:
        query = query.where(Transaction.transaction_type == transaction_type)
    if start_date:
        query = query.where(Transaction.transaction_date >= start_date)
    if end_date:
        query = query.where(Transaction.transaction_date <= end_date)
    
    transactions = session.exec(query).all()
    
    # Group by category
    category_data = {}
    total_amount = Decimal('0')
    
    for transaction in transactions:
        category = transaction.category
        
        if category not in category_data:
            category_data[category] = {
                'amount': Decimal('0'),
                'count': 0
            }
        
        category_data[category]['amount'] += transaction.amount
        category_data[category]['count'] += 1
        total_amount += transaction.amount
    
    # Convert to response format with percentages
    category_summaries = []
    for category, data in category_data.items():
        percentage = float(data['amount'] / total_amount * 100) if total_amount > 0 else 0
        
        category_summaries.append(CategorySummary(
            category=category,
            total_amount=data['amount'],
            transaction_count=data['count'],
            percentage=round(percentage, 2)
        ))
    
    # Sort by amount descending
    category_summaries.sort(key=lambda x: x.total_amount, reverse=True)
    
    return category_summaries

@router.get("/spending-trend")
def get_spending_trend(
    months: int = Query(default=6, ge=1, le=24, description="Number of months to include in trend"),
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Get spending trend over the last N months."""
    
    # Get transactions for the specified period
    query = select(Transaction).where(
        Transaction.user_id == current_user.id,
        Transaction.transaction_type == TransactionType.EXPENSE
    )
    
    transactions = session.exec(query).all()
    
    # Group by month for the last N months
    monthly_spending = {}
    current_date = datetime.now()
    
    for i in range(months):
        month_date = datetime(current_date.year, current_date.month, 1)
        if current_date.month - i > 0:
            month_date = datetime(current_date.year, current_date.month - i, 1)
        else:
            year_offset = (i - current_date.month) // 12 + 1
            month = 12 - ((i - current_date.month) % 12)
            month_date = datetime(current_date.year - year_offset, month, 1)
        
        month_key = month_date.strftime("%Y-%m")
        monthly_spending[month_key] = {
            'month': month_date.strftime("%B"),
            'year': month_date.year,
            'amount': Decimal('0')
        }
    
    # Aggregate spending by month
    for transaction in transactions:
        if transaction.transaction_date:
            month_key = transaction.transaction_date.strftime("%Y-%m")
            if month_key in monthly_spending:
                monthly_spending[month_key]['amount'] += transaction.amount
    
    # Convert to list and sort
    trend_data = list(monthly_spending.values())
    trend_data.sort(key=lambda x: (x['year'], datetime.strptime(x['month'], '%B').month))
    
    return {
        "period_months": months,
        "trend_data": trend_data,
        "average_monthly_spending": sum(item['amount'] for item in trend_data) / len(trend_data) if trend_data else 0
    }