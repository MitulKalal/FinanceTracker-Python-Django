"""
Shared helpers for the transactions app.
Keeping queryset scoping in one place means role logic
only has to change here if it ever needs to.
"""
from .models import Transaction


def scoped_transactions(user):
    """
    Return a Transaction queryset scoped to what `user` is allowed to see.
    Admins and analysts see all records; viewers only see their own.
    """
    qs = Transaction.objects.select_related('category', 'user')
    if user.is_admin_user or user.is_analyst:
        return qs.all()
    return qs.filter(user=user)
