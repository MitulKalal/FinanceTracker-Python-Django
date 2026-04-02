"""
Tests for the transactions app.

Run with: python manage.py test transactions
"""
from decimal import Decimal
from datetime import date, timedelta

from django.test import TestCase
from django.contrib.auth import get_user_model

from rest_framework.test import APIClient
from rest_framework import status

from transactions.models import Transaction, Category

User = get_user_model()


def make_user(username, role, password='testpass123'):
    u = User.objects.create_user(username=username, password=password, role=role)
    return u


def get_token(client, username, password='testpass123'):
    resp = client.post('/api/auth/login/', {'username': username, 'password': password})
    return resp.data['access']


class TransactionModelTests(TestCase):
    def setUp(self):
        self.user = make_user('testuser', 'admin')
        self.category = Category.objects.create(name='Food', color='#ff0000')

    def test_str_representation(self):
        txn = Transaction.objects.create(
            user=self.user,
            amount=Decimal('100.00'),
            transaction_type='expense',
            category=self.category,
            date=date.today(),
        )
        self.assertIn('expense', str(txn).lower())
        self.assertIn('100.00', str(txn))

    def test_amount_is_decimal(self):
        txn = Transaction.objects.create(
            user=self.user,
            amount=Decimal('49.99'),
            transaction_type='income',
            date=date.today(),
        )
        self.assertEqual(txn.amount, Decimal('49.99'))


class TransactionAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.admin = make_user('admin_user', 'admin')
        self.analyst = make_user('analyst_user', 'analyst')
        self.viewer = make_user('viewer_user', 'viewer')

        self.category = Category.objects.create(name='Salary', color='#22c55e')

        self.admin_token = get_token(self.client, 'admin_user')
        self.analyst_token = get_token(self.client, 'analyst_user')
        self.viewer_token = get_token(self.client, 'viewer_user')

        # a transaction owned by admin
        self.txn = Transaction.objects.create(
            user=self.admin,
            amount=Decimal('500.00'),
            transaction_type='income',
            category=self.category,
            date=date.today(),
            notes='Test salary',
        )

    def auth(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    # --- creation ---

    def test_admin_can_create_transaction(self):
        self.auth(self.admin_token)
        resp = self.client.post('/api/transactions/', {
            'amount': '200.00',
            'transaction_type': 'expense',
            'category': self.category.id,
            'date': date.today().isoformat(),
            'notes': 'Groceries',
        })
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resp.data['notes'], 'Groceries')

    def test_analyst_can_create_transaction(self):
        self.auth(self.analyst_token)
        resp = self.client.post('/api/transactions/', {
            'amount': '75.00',
            'transaction_type': 'expense',
            'date': date.today().isoformat(),
        })
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)

    def test_viewer_cannot_create_transaction(self):
        self.auth(self.viewer_token)
        resp = self.client.post('/api/transactions/', {
            'amount': '50.00',
            'transaction_type': 'expense',
            'date': date.today().isoformat(),
        })
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    # --- validation ---

    def test_zero_amount_rejected(self):
        self.auth(self.admin_token)
        resp = self.client.post('/api/transactions/', {
            'amount': '0.00',
            'transaction_type': 'expense',
            'date': date.today().isoformat(),
        })
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_negative_amount_rejected(self):
        self.auth(self.admin_token)
        resp = self.client.post('/api/transactions/', {
            'amount': '-10.00',
            'transaction_type': 'expense',
            'date': date.today().isoformat(),
        })
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_future_date_rejected(self):
        self.auth(self.admin_token)
        future = (date.today() + timedelta(days=5)).isoformat()
        resp = self.client.post('/api/transactions/', {
            'amount': '100.00',
            'transaction_type': 'income',
            'date': future,
        })
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_type_rejected(self):
        self.auth(self.admin_token)
        resp = self.client.post('/api/transactions/', {
            'amount': '100.00',
            'transaction_type': 'whatever',
            'date': date.today().isoformat(),
        })
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    # --- retrieval ---

    def test_viewer_can_list_transactions(self):
        self.auth(self.viewer_token)
        resp = self.client.get('/api/transactions/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

    def test_unauthenticated_request_blocked(self):
        self.client.credentials()  # clear auth
        resp = self.client.get('/api/transactions/')
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_admin_sees_all_transactions(self):
        # analyst creates their own transaction
        Transaction.objects.create(
            user=self.analyst,
            amount=Decimal('100.00'),
            transaction_type='expense',
            date=date.today(),
        )
        self.auth(self.admin_token)
        resp = self.client.get('/api/transactions/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(resp.data['count'], 2)

    def test_viewer_only_sees_own_transactions(self):
        # viewer has no transactions — should get empty list
        self.auth(self.viewer_token)
        resp = self.client.get('/api/transactions/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['count'], 0)

    # --- update ---

    def test_admin_can_update_transaction(self):
        self.auth(self.admin_token)
        resp = self.client.patch(f'/api/transactions/{self.txn.id}/', {
            'notes': 'Updated note'
        })
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['notes'], 'Updated note')

    def test_viewer_cannot_update_transaction(self):
        self.auth(self.viewer_token)
        resp = self.client.patch(f'/api/transactions/{self.txn.id}/', {
            'notes': 'Sneaky edit'
        })
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    # --- delete ---

    def test_admin_can_delete_transaction(self):
        self.auth(self.admin_token)
        resp = self.client.delete(f'/api/transactions/{self.txn.id}/')
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)

    def test_analyst_cannot_delete_transaction(self):
        self.auth(self.analyst_token)
        resp = self.client.delete(f'/api/transactions/{self.txn.id}/')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    # --- filtering ---

    def test_filter_by_type(self):
        self.auth(self.admin_token)
        Transaction.objects.create(
            user=self.admin, amount=Decimal('50'), transaction_type='expense', date=date.today()
        )
        resp = self.client.get('/api/transactions/?transaction_type=expense')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        for item in resp.data['results']:
            self.assertEqual(item['transaction_type'], 'expense')

    def test_filter_by_date_range(self):
        self.auth(self.admin_token)
        resp = self.client.get(
            f'/api/transactions/?date_from={date.today()}&date_to={date.today()}'
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)


class TransactionFilterTests(TestCase):
    """Focused tests just for filtering logic."""

    def setUp(self):
        self.client = APIClient()
        self.admin = make_user('fadmin', 'admin')
        self.token = get_token(self.client, 'fadmin')

        cat = Category.objects.create(name='Rent')
        today = date.today()

        Transaction.objects.create(user=self.admin, amount=Decimal('1000'), transaction_type='expense', category=cat, date=today)
        Transaction.objects.create(user=self.admin, amount=Decimal('3000'), transaction_type='income', date=today)
        Transaction.objects.create(user=self.admin, amount=Decimal('200'), transaction_type='expense', date=today - timedelta(days=40))

    def auth(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')

    def test_amount_min_filter(self):
        self.auth()
        resp = self.client.get('/api/transactions/?amount_min=2000')
        self.assertEqual(resp.status_code, 200)
        for item in resp.data['results']:
            self.assertGreaterEqual(float(item['amount']), 2000)

    def test_amount_max_filter(self):
        self.auth()
        resp = self.client.get('/api/transactions/?amount_max=500')
        self.assertEqual(resp.status_code, 200)
        for item in resp.data['results']:
            self.assertLessEqual(float(item['amount']), 500)


class AnalyticsAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = make_user('aadmin', 'admin')
        self.analyst = make_user('aanalyst', 'analyst')
        self.viewer = make_user('aviewer', 'viewer')

        self.admin_token = get_token(self.client, 'aadmin')
        self.analyst_token = get_token(self.client, 'aanalyst')
        self.viewer_token = get_token(self.client, 'aviewer')

        today = date.today()
        Transaction.objects.create(user=self.admin, amount=Decimal('5000'), transaction_type='income', date=today)
        Transaction.objects.create(user=self.admin, amount=Decimal('1200'), transaction_type='expense', date=today)

    def auth(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_overview_returns_correct_balance(self):
        self.auth(self.admin_token)
        resp = self.client.get('/api/analytics/overview/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Decimal(str(resp.data['total_income'])), Decimal('5000'))
        self.assertEqual(Decimal(str(resp.data['total_expenses'])), Decimal('1200'))
        self.assertEqual(Decimal(str(resp.data['balance'])), Decimal('3800'))

    def test_viewer_can_access_overview(self):
        self.auth(self.viewer_token)
        resp = self.client.get('/api/analytics/overview/')
        self.assertEqual(resp.status_code, 200)

    def test_viewer_blocked_from_category_breakdown(self):
        self.auth(self.viewer_token)
        resp = self.client.get('/api/analytics/categories/')
        self.assertEqual(resp.status_code, 403)

    def test_analyst_can_access_monthly(self):
        self.auth(self.analyst_token)
        resp = self.client.get('/api/analytics/monthly/')
        self.assertEqual(resp.status_code, 200)

    def test_recent_activity_days_validation(self):
        self.auth(self.admin_token)
        resp = self.client.get('/api/analytics/recent/?days=999')
        self.assertEqual(resp.status_code, 400)

    def test_recent_activity_invalid_days_string(self):
        self.auth(self.admin_token)
        resp = self.client.get('/api/analytics/recent/?days=abc')
        self.assertEqual(resp.status_code, 400)

    def test_category_breakdown_invalid_type(self):
        self.auth(self.analyst_token)
        resp = self.client.get('/api/analytics/categories/?type=random')
        self.assertEqual(resp.status_code, 400)


class ExportTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = make_user('exp_admin', 'admin')
        self.viewer = make_user('exp_viewer', 'viewer')
        self.token = get_token(self.client, 'exp_admin')
        self.viewer_token = get_token(self.client, 'exp_viewer')

        cat = Category.objects.create(name='Bills')
        Transaction.objects.create(
            user=self.admin, amount=Decimal('120.00'),
            transaction_type='expense', category=cat, date=date.today(), notes='Electric'
        )
        Transaction.objects.create(
            user=self.admin, amount=Decimal('3000.00'),
            transaction_type='income', date=date.today()
        )

    def auth(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_csv_export_returns_file(self):
        self.auth(self.token)
        resp = self.client.get('/api/transactions/export/?format=csv')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Content-Type'], 'text/csv')
        self.assertIn('attachment', resp['Content-Disposition'])
        self.assertIn('transactions.csv', resp['Content-Disposition'])

    def test_json_export_returns_file(self):
        self.auth(self.token)
        resp = self.client.get('/api/transactions/export/?format=json')
        self.assertEqual(resp.status_code, 200)
        self.assertIn('application/json', resp['Content-Type'])
        self.assertIn('transactions.json', resp['Content-Disposition'])

    def test_legacy_file_format_param_still_works(self):
        self.auth(self.token)
        resp = self.client.get('/api/transactions/export/?file_format=csv')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Content-Type'], 'text/csv')

    def test_export_with_type_filter(self):
        self.auth(self.token)
        resp = self.client.get('/api/transactions/export/?format=csv&transaction_type=expense')
        self.assertEqual(resp.status_code, 200)
        content = resp.content.decode()
        # should have header row + 1 expense row only
        rows = [r for r in content.strip().split('\n') if r]
        self.assertEqual(len(rows), 2)  # header + 1 row

    def test_invalid_format_rejected(self):
        self.auth(self.token)
        resp = self.client.get('/api/transactions/export/?format=xml')
        self.assertEqual(resp.status_code, 400)

    def test_unauthenticated_export_blocked(self):
        self.client.credentials()
        resp = self.client.get('/api/transactions/export/?format=csv')
        self.assertEqual(resp.status_code, 401)

    def test_viewer_exports_only_own_data(self):
        self.auth(self.viewer_token)
        resp = self.client.get('/api/transactions/export/?format=csv')
        self.assertEqual(resp.status_code, 200)
        content = resp.content.decode()
        rows = [r for r in content.strip().split('\n') if r]
        # viewer has no transactions — only header row
        self.assertEqual(len(rows), 1)


class YearlyAnalyticsTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.analyst = make_user('yr_analyst', 'analyst')
        self.viewer = make_user('yr_viewer', 'viewer')
        self.analyst_token = get_token(self.client, 'yr_analyst')
        self.viewer_token = get_token(self.client, 'yr_viewer')

        Transaction.objects.create(
            user=self.analyst, amount=Decimal('5000'),
            transaction_type='income', date=date.today()
        )
        Transaction.objects.create(
            user=self.analyst, amount=Decimal('2000'),
            transaction_type='expense', date=date.today()
        )

    def auth(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_yearly_returns_correct_shape(self):
        self.auth(self.analyst_token)
        resp = self.client.get('/api/analytics/yearly/')
        self.assertEqual(resp.status_code, 200)
        self.assertIsInstance(resp.data, list)
        self.assertGreater(len(resp.data), 0)
        row = resp.data[0]
        self.assertIn('year', row)
        self.assertIn('income', row)
        self.assertIn('expense', row)
        self.assertIn('net', row)

    def test_yearly_net_is_correct(self):
        self.auth(self.analyst_token)
        resp = self.client.get('/api/analytics/yearly/')
        current_year = str(date.today().year)
        year_row = next((r for r in resp.data if r['year'] == current_year), None)
        self.assertIsNotNone(year_row)
        self.assertEqual(Decimal(str(year_row['net'])), Decimal('3000'))

    def test_viewer_cannot_access_yearly(self):
        self.auth(self.viewer_token)
        resp = self.client.get('/api/analytics/yearly/')
        self.assertEqual(resp.status_code, 403)


class UserAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = make_user('mgr_admin', 'admin')
        self.viewer = make_user('mgr_viewer', 'viewer')

        self.admin_token = get_token(self.client, 'mgr_admin')
        self.viewer_token = get_token(self.client, 'mgr_viewer')

    def auth(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_admin_can_list_users(self):
        self.auth(self.admin_token)
        resp = self.client.get('/api/users/')
        self.assertEqual(resp.status_code, 200)

    def test_viewer_cannot_list_users(self):
        self.auth(self.viewer_token)
        resp = self.client.get('/api/users/')
        self.assertEqual(resp.status_code, 403)

    def test_anyone_can_view_own_profile(self):
        self.auth(self.viewer_token)
        resp = self.client.get('/api/users/me/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data['username'], 'mgr_viewer')

    def test_admin_can_create_user(self):
        self.auth(self.admin_token)
        resp = self.client.post('/api/users/register/', {
            'username': 'new_person',
            'password': 'newpass123',
            'email': 'new@example.com',
            'role': 'viewer',
        })
        self.assertEqual(resp.status_code, 201)

    def test_viewer_cannot_create_user(self):
        self.auth(self.viewer_token)
        resp = self.client.post('/api/users/register/', {
            'username': 'sneaky',
            'password': 'sneaky123',
            'role': 'admin',
        })
        self.assertEqual(resp.status_code, 403)

    def test_login_with_bad_credentials(self):
        resp = self.client.post('/api/auth/login/', {
            'username': 'mgr_admin',
            'password': 'wrongpassword',
        })
        self.assertEqual(resp.status_code, 401)

    def test_login_missing_fields(self):
        resp = self.client.post('/api/auth/login/', {'username': 'mgr_admin'})
        self.assertEqual(resp.status_code, 400)
