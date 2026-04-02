from rest_framework import serializers

from transactions.serializers import TransactionSerializer
from users.serializers import UserSerializer


class ErrorDetailSerializer(serializers.Serializer):
    detail = serializers.CharField()


class HealthCheckResponseSerializer(serializers.Serializer):
    status = serializers.CharField()


class LoginRequestSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class LoginResponseSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()
    user = UserSerializer()


class OverviewResponseSerializer(serializers.Serializer):
    total_income = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_expenses = serializers.DecimalField(max_digits=12, decimal_places=2)
    balance = serializers.DecimalField(max_digits=12, decimal_places=2)
    transaction_count = serializers.IntegerField()


class CategoryBreakdownItemSerializer(serializers.Serializer):
    category = serializers.CharField()
    color = serializers.CharField(allow_blank=True, allow_null=True)
    total = serializers.DecimalField(max_digits=12, decimal_places=2)
    count = serializers.IntegerField()
    percentage = serializers.DecimalField(max_digits=5, decimal_places=2)


class MonthlyTotalsItemSerializer(serializers.Serializer):
    month = serializers.CharField(help_text='Month in YYYY-MM format.')
    income = serializers.DecimalField(max_digits=12, decimal_places=2)
    expense = serializers.DecimalField(max_digits=12, decimal_places=2)
    net = serializers.DecimalField(max_digits=12, decimal_places=2)


class YearlySummaryItemSerializer(serializers.Serializer):
    year = serializers.CharField(help_text='Year in YYYY format.')
    income = serializers.DecimalField(max_digits=12, decimal_places=2)
    expense = serializers.DecimalField(max_digits=12, decimal_places=2)
    net = serializers.DecimalField(max_digits=12, decimal_places=2)


class RecentActivityResponseSerializer(serializers.Serializer):
    period_days = serializers.IntegerField()
    since = serializers.DateField()
    income = serializers.DecimalField(max_digits=12, decimal_places=2)
    expenses = serializers.DecimalField(max_digits=12, decimal_places=2)
    net = serializers.DecimalField(max_digits=12, decimal_places=2)
    recent_transactions = TransactionSerializer(many=True)
