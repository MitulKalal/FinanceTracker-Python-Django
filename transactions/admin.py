from django.contrib import admin
from .models import Transaction, Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'color']
    search_fields = ['name']


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['user', 'transaction_type', 'amount', 'category', 'date', 'created_at']
    list_filter = ['transaction_type', 'category', 'date']
    search_fields = ['notes', 'user__username']
    date_hierarchy = 'date'
    ordering = ['-date']
