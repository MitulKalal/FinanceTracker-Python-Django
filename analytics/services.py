from django.db.models import Sum, Count, Avg, Q
from django.db.models.functions import TruncMonth, TruncYear
from decimal import Decimal
from datetime import date, timedelta

from transactions.models import Transaction


def _base_qs(user):
    """
    Return a queryset scoped to the right user.
    Admins and analysts see everything; viewers only their own.
    """
    qs = Transaction.objects.select_related('category', 'user')
    if user.is_admin_user or user.is_analyst:
        return qs.all()
    return qs.filter(user=user)


def get_overview(user):
    """High-level balance summary."""
    qs = _base_qs(user)

    totals = qs.aggregate(
        total_income=Sum('amount', filter=Q(transaction_type='income')),
        total_expenses=Sum('amount', filter=Q(transaction_type='expense')),
    )

    income = totals['total_income'] or Decimal('0')
    expenses = totals['total_expenses'] or Decimal('0')

    return {
        'total_income': income,
        'total_expenses': expenses,
        'balance': income - expenses,
        'transaction_count': qs.count(),
    }


def get_category_breakdown(user, transaction_type=None):
    """How much was spent/earned per category."""
    qs = _base_qs(user)

    if transaction_type:
        qs = qs.filter(transaction_type=transaction_type)

    rows = (
        qs
        .values('category__name', 'category__color')
        .annotate(total=Sum('amount'), count=Count('id'))
        .order_by('-total')
    )

    # calculate percentage share of each category
    grand_total = sum(r['total'] for r in rows) or Decimal('1')
    result = []
    for row in rows:
        result.append({
            'category': row['category__name'] or 'Uncategorised',
            'color': row['category__color'],
            'total': row['total'],
            'count': row['count'],
            'percentage': round((row['total'] / grand_total) * 100, 2),
        })
    return result


def get_monthly_totals(user, year=None):
    """Month-by-month income vs expense breakdown."""
    qs = _base_qs(user)

    if year:
        qs = qs.filter(date__year=year)

    rows = (
        qs
        .annotate(month=TruncMonth('date'))
        .values('month', 'transaction_type')
        .annotate(total=Sum('amount'))
        .order_by('month')
    )

    # pivot the flat rows into a nicer shape per month
    monthly = {}
    for row in rows:
        key = row['month'].strftime('%Y-%m')
        if key not in monthly:
            monthly[key] = {'month': key, 'income': Decimal('0'), 'expense': Decimal('0')}
        monthly[key][row['transaction_type']] = row['total']

    for m in monthly.values():
        m['net'] = m['income'] - m['expense']

    return list(monthly.values())


def get_recent_activity(user, days=30):
    """Quick look at what happened in the last N days."""
    since = date.today() - timedelta(days=days)
    qs = _base_qs(user).filter(date__gte=since)

    totals = qs.aggregate(
        income=Sum('amount', filter=Q(transaction_type='income')),
        expenses=Sum('amount', filter=Q(transaction_type='expense')),
    )

    recent_txns = qs.order_by('-date', '-created_at')[:10]

    # import here to avoid circular at module level
    from transactions.serializers import TransactionSerializer
    return {
        'period_days': days,
        'since': since.isoformat(),
        'income': totals['income'] or Decimal('0'),
        'expenses': totals['expenses'] or Decimal('0'),
        'net': (totals['income'] or Decimal('0')) - (totals['expenses'] or Decimal('0')),
        'recent_transactions': recent_txns,  # views will serialize this
    }


def get_yearly_summary(user):
    """Year-over-year totals — useful for trend analysis."""
    qs = _base_qs(user)

    rows = (
        qs
        .annotate(year=TruncYear('date'))
        .values('year', 'transaction_type')
        .annotate(total=Sum('amount'))
        .order_by('year')
    )

    yearly = {}
    for row in rows:
        key = row['year'].strftime('%Y')
        if key not in yearly:
            yearly[key] = {'year': key, 'income': Decimal('0'), 'expense': Decimal('0')}
        yearly[key][row['transaction_type']] = row['total']

    for y in yearly.values():
        y['net'] = y['income'] - y['expense']

    return list(yearly.values())
