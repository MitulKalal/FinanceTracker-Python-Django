"""
Management command to seed the database with demo data.
Run: python manage.py seed_data

Creates 3 users (one per role), some categories, and ~60 transactions
spread across the last 6 months so the analytics endpoints have
something interesting to show.
"""
import random
from datetime import date, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

from transactions.models import Category, Transaction

User = get_user_model()


CATEGORIES = [
    ('Salary', '#22c55e', 'income'),
    ('Freelance', '#84cc16', 'income'),
    ('Investments', '#06b6d4', 'income'),
    ('Groceries', '#f97316', 'expense'),
    ('Rent', '#ef4444', 'expense'),
    ('Utilities', '#f59e0b', 'expense'),
    ('Entertainment', '#8b5cf6', 'expense'),
    ('Transport', '#3b82f6', 'expense'),
    ('Healthcare', '#ec4899', 'expense'),
    ('Dining', '#14b8a6', 'expense'),
]

INCOME_NOTES = [
    'Monthly salary', 'Client project payment', 'Dividend payout',
    'Bonus', 'Freelance website build', 'Consulting invoice',
]

EXPENSE_NOTES = [
    'Weekly grocery run', 'Monthly rent', 'Electricity bill',
    'Netflix + Spotify', 'Uber rides', 'Doctor visit',
    'Restaurant dinner', 'Internet bill', 'Gym membership',
    'Bus pass', 'Online course', 'Birthday gift',
]


class Command(BaseCommand):
    help = 'Seeds the database with demo users, categories, and transactions.'

    def handle(self, *args, **options):
        self.stdout.write('Seeding demo data...')

        # --- users ---
        users = {}
        user_defs = [
            ('admin_user', 'admin@example.com', 'admin123', 'admin'),
            ('analyst_user', 'analyst@example.com', 'analyst123', 'analyst'),
            ('viewer_user', 'viewer@example.com', 'viewer123', 'viewer'),
        ]
        for username, email, password, role in user_defs:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'email': email, 'role': role}
            )
            if created:
                user.set_password(password)
                user.save()
                self.stdout.write(f'  Created user: {username} ({role})')
            users[role] = user

        # --- categories ---
        cats = {}
        for name, color, _ in CATEGORIES:
            cat, _ = Category.objects.get_or_create(name=name, defaults={'color': color})
            cats[name] = cat

        # --- transactions ---
        income_cats = [cats[n] for n, _, t in CATEGORIES if t == 'income']
        expense_cats = [cats[n] for n, _, t in CATEGORIES if t == 'expense']

        today = date.today()
        created_count = 0

        # spread transactions across admin and analyst accounts
        for user in [users['admin'], users['analyst']]:
            for i in range(30):
                txn_date = today - timedelta(days=random.randint(0, 180))

                is_income = random.random() < 0.35  # roughly 35% income, 65% expense
                if is_income:
                    amount = Decimal(str(round(random.uniform(500, 5000), 2)))
                    category = random.choice(income_cats)
                    notes = random.choice(INCOME_NOTES)
                    txn_type = Transaction.INCOME
                else:
                    amount = Decimal(str(round(random.uniform(10, 800), 2)))
                    category = random.choice(expense_cats)
                    notes = random.choice(EXPENSE_NOTES)
                    txn_type = Transaction.EXPENSE

                Transaction.objects.create(
                    user=user,
                    amount=amount,
                    transaction_type=txn_type,
                    category=category,
                    date=txn_date,
                    notes=notes,
                )
                created_count += 1

        self.stdout.write(self.style.SUCCESS(
            f'\nDone! Created {created_count} transactions.\n'
            f'\nLogin credentials:\n'
            f'  admin_user   / admin123   (admin role)\n'
            f'  analyst_user / analyst123 (analyst role)\n'
            f'  viewer_user  / viewer123  (viewer role)\n'
        ))
