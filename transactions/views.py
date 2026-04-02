from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from django.shortcuts import get_object_or_404

from .models import Transaction, Category
from .serializers import (
    TransactionSerializer,
    TransactionCreateSerializer,
    CategorySerializer,
)
from .filters import TransactionFilter
from .export import ExportView
from .services import scoped_transactions
from users.permissions import IsAdminUser, IsOwnerOrAdmin

class TransactionListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    filterset_class = TransactionFilter
    search_fields = ['notes', 'category__name']
    ordering_fields = ['date', 'amount', 'created_at']

    def get_queryset(self):
        return scoped_transactions(self.request.user)

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TransactionCreateSerializer
        return TransactionSerializer

    def create(self, request, *args, **kwargs):
        # viewers can't create records — that's an analyst/admin thing
        if request.user.role == 'viewer':
            return Response(
                {'detail': 'Viewers cannot create transactions.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().create(request, *args, **kwargs)


class TransactionDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Transaction.objects.select_related('category', 'user')
    permission_classes = [IsAuthenticated, IsOwnerOrAdmin]

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return TransactionCreateSerializer
        return TransactionSerializer

    def update(self, request, *args, **kwargs):
        if request.user.role == 'viewer':
            return Response(
                {'detail': 'Viewers cannot modify transactions.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        if not request.user.is_admin_user:
            return Response(
                {'detail': 'Only admins can delete transactions.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().destroy(request, *args, **kwargs)


# --- Category endpoints ---

class CategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        if not request.user.is_admin_user:
            return Response(
                {'detail': 'Only admins can create categories.'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().create(request, *args, **kwargs)


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminUser]
