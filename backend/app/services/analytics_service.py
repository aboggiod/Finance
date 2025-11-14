"""
Analytics Service
Financial analytics and reporting
"""
from sqlalchemy import func, extract
from datetime import datetime, timedelta, date
from decimal import Decimal
import calendar

from ..models import db, Bill, CreditAccount, Income, PlaidTransaction, Subscription, Goal


class AnalyticsService:
    """Analytics and reporting service"""

    @staticmethod
    def get_spending_by_category(user_id, start_date=None, end_date=None):
        """
        Get spending broken down by category

        Args:
            user_id: User ID
            start_date: Start date (default: 30 days ago)
            end_date: End date (default: today)

        Returns:
            list: Category spending data
        """
        if not start_date:
            start_date = date.today() - timedelta(days=30)
        if not end_date:
            end_date = date.today()

        # Get bills paid in period
        bills = db.session.query(
            Bill.category,
            func.sum(Bill.amount).label('total')
        ).filter(
            Bill.user_id == user_id,
            Bill.status == 'paid',
            Bill.last_paid_date >= start_date,
            Bill.last_paid_date <= end_date
        ).group_by(Bill.category).all()

        return [{'category': b.category, 'amount': float(b.total)} for b in bills]

    @staticmethod
    def get_monthly_summary(user_id, year=None, month=None):
        """
        Get monthly financial summary

        Args:
            user_id: User ID
            year: Year (default: current year)
            month: Month (default: current month)

        Returns:
            dict: Monthly summary
        """
        if not year:
            year = date.today().year
        if not month:
            month = date.today().month

        # Get first and last day of month
        first_day = date(year, month, 1)
        last_day = date(year, month, calendar.monthrange(year, month)[1])

        # Calculate income
        income_total = db.session.query(func.sum(Income.amount)).filter(
            Income.user_id == user_id,
            Income.status == 'received',
            Income.date_received >= first_day,
            Income.date_received <= last_day
        ).scalar() or 0

        # Calculate expenses (paid bills)
        expenses_total = db.session.query(func.sum(Bill.amount)).filter(
            Bill.user_id == user_id,
            Bill.status == 'paid',
            Bill.last_paid_date >= first_day,
            Bill.last_paid_date <= last_day
        ).scalar() or 0

        # Count bills
        bills_paid = db.session.query(func.count(Bill.id)).filter(
            Bill.user_id == user_id,
            Bill.status == 'paid',
            Bill.last_paid_date >= first_day,
            Bill.last_paid_date <= last_day
        ).scalar() or 0

        bills_upcoming = db.session.query(func.count(Bill.id)).filter(
            Bill.user_id == user_id,
            Bill.status.in_(['pending', 'overdue'])
        ).scalar() or 0

        # Credit utilization
        credit_data = db.session.query(
            func.sum(CreditAccount.current_balance).label('total_balance'),
            func.sum(CreditAccount.credit_limit).label('total_limit')
        ).filter(
            CreditAccount.user_id == user_id,
            CreditAccount.account_type == 'credit_card',
            CreditAccount.credit_limit.isnot(None)
        ).first()

        credit_utilization = 0
        if credit_data and credit_data.total_limit and credit_data.total_limit > 0:
            credit_utilization = (float(credit_data.total_balance) / float(credit_data.total_limit)) * 100

        return {
            'year': year,
            'month': month,
            'income': float(income_total),
            'expenses': float(expenses_total),
            'net': float(income_total - expenses_total),
            'bills_paid': bills_paid,
            'bills_upcoming': bills_upcoming,
            'credit_utilization': round(credit_utilization, 1)
        }

    @staticmethod
    def get_spending_trends(user_id, months=6):
        """
        Get spending trends over time

        Args:
            user_id: User ID
            months: Number of months to analyze

        Returns:
            list: Monthly spending data
        """
        trends = []
        today = date.today()

        for i in range(months):
            # Calculate month
            target_date = today - timedelta(days=30 * i)
            year = target_date.year
            month = target_date.month

            summary = AnalyticsService.get_monthly_summary(user_id, year, month)
            trends.append(summary)

        return list(reversed(trends))

    @staticmethod
    def get_goals_progress(user_id):
        """
        Get progress on financial goals

        Args:
            user_id: User ID

        Returns:
            list: Goals with progress
        """
        goals = Goal.query.filter_by(user_id=user_id, status='active').all()

        return [{
            'id': g.id,
            'name': g.name,
            'emoji': g.emoji,
            'target_amount': float(g.target_amount),
            'current_amount': float(g.current_amount),
            'progress_percentage': g.progress_percentage,
            'target_date': g.target_date.isoformat() if g.target_date else None
        } for g in goals]

    @staticmethod
    def get_subscription_analysis(user_id):
        """
        Analyze subscription spending

        Args:
            user_id: User ID

        Returns:
            dict: Subscription analysis
        """
        subscriptions = Subscription.query.filter_by(
            user_id=user_id,
            status='active'
        ).all()

        monthly_total = 0
        annual_total = 0

        for sub in subscriptions:
            if sub.billing_cycle == 'monthly':
                monthly_total += float(sub.amount)
                annual_total += float(sub.amount) * 12
            elif sub.billing_cycle == 'annual':
                annual_total += float(sub.amount)
                monthly_total += float(sub.amount) / 12
            elif sub.billing_cycle == 'quarterly':
                annual_total += float(sub.amount) * 4
                monthly_total += float(sub.amount) * 4 / 12

        return {
            'total_subscriptions': len(subscriptions),
            'monthly_cost': round(monthly_total, 2),
            'annual_cost': round(annual_total, 2),
            'subscriptions': [s.to_dict() for s in subscriptions]
        }

    @staticmethod
    def get_credit_overview(user_id):
        """
        Get credit accounts overview

        Args:
            user_id: User ID

        Returns:
            dict: Credit overview
        """
        cards = CreditAccount.query.filter_by(
            user_id=user_id,
            account_type='credit_card'
        ).all()

        loans = CreditAccount.query.filter_by(
            user_id=user_id,
            account_type='loan'
        ).all()

        total_credit_balance = sum(float(c.current_balance) for c in cards)
        total_credit_limit = sum(float(c.credit_limit) for c in cards if c.credit_limit)
        total_loan_balance = sum(float(l.current_balance) for l in loans)

        utilization = 0
        if total_credit_limit > 0:
            utilization = (total_credit_balance / total_credit_limit) * 100

        return {
            'total_credit_cards': len(cards),
            'total_loans': len(loans),
            'total_credit_balance': round(total_credit_balance, 2),
            'total_credit_limit': round(total_credit_limit, 2),
            'total_loan_balance': round(total_loan_balance, 2),
            'overall_utilization': round(utilization, 1),
            'total_debt': round(total_credit_balance + total_loan_balance, 2)
        }

    @staticmethod
    def detect_recurring_transactions(user_id):
        """
        Detect recurring transactions from Plaid data

        Args:
            user_id: User ID

        Returns:
            list: Potential recurring transactions
        """
        # This is a simplified version - in production, use more sophisticated detection
        # Query transactions grouped by merchant and amount
        recurring = db.session.query(
            PlaidTransaction.merchant_name,
            PlaidTransaction.amount,
            func.count(PlaidTransaction.id).label('count')
        ).join(
            PlaidAccount
        ).join(
            PlaidItem
        ).filter(
            PlaidItem.user_id == user_id,
            PlaidTransaction.merchant_name.isnot(None)
        ).group_by(
            PlaidTransaction.merchant_name,
            PlaidTransaction.amount
        ).having(
            func.count(PlaidTransaction.id) >= 3
        ).all()

        return [{
            'merchant': r.merchant_name,
            'amount': float(r.amount),
            'frequency': r.count
        } for r in recurring]
