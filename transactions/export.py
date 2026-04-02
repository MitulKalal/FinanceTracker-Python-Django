"""
Export endpoints — let users download their transaction data.

GET /api/transactions/export/?format=csv
GET /api/transactions/export/?format=json

Supports the same filters as the main list endpoint so users can
export just a specific date range, type, etc.
"""
import csv
import json
from datetime import date
from decimal import Decimal

from django.http import HttpResponse, JsonResponse

from rest_framework.negotiation import DefaultContentNegotiation
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, OpenApiTypes, extend_schema

from finance_tracker.schema import ErrorDetailSerializer
from .models import Transaction
from .filters import TransactionFilter
from .services import scoped_transactions


class DecimalEncoder(json.JSONEncoder):
    """json module doesn't handle Decimal by default."""
    def default(self, obj):
        if isinstance(obj, Decimal):
            return str(obj)
        if isinstance(obj, date):
            return obj.isoformat()
        return super().default(obj)


class IgnoreURLFormatOverrideContentNegotiation(DefaultContentNegotiation):
    """Let this view use ?format=... for export type instead of renderer lookup."""

    def filter_renderers(self, renderers, format):
        return renderers


class ExportView(APIView):
    permission_classes = [IsAuthenticated]
    content_negotiation_class = IgnoreURLFormatOverrideContentNegotiation

    @extend_schema(
        tags=['Transactions'],
        summary='Export transactions',
        description='Download transactions as CSV or JSON. Supports the same filters as the list endpoint.',
        parameters=[
            OpenApiParameter(
                name='format',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                enum=['csv', 'json'],
                description='Preferred export format.',
            ),
            OpenApiParameter(
                name='file_format',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                enum=['csv', 'json'],
                description='Legacy alias for format.',
            ),
            OpenApiParameter(name='transaction_type', type=OpenApiTypes.STR, location=OpenApiParameter.QUERY, required=False),
            OpenApiParameter(name='category', type=OpenApiTypes.INT, location=OpenApiParameter.QUERY, required=False),
            OpenApiParameter(name='date_from', type=OpenApiTypes.DATE, location=OpenApiParameter.QUERY, required=False),
            OpenApiParameter(name='date_to', type=OpenApiTypes.DATE, location=OpenApiParameter.QUERY, required=False),
            OpenApiParameter(name='month', type=OpenApiTypes.INT, location=OpenApiParameter.QUERY, required=False),
            OpenApiParameter(name='year', type=OpenApiTypes.INT, location=OpenApiParameter.QUERY, required=False),
            OpenApiParameter(name='amount_min', type=OpenApiTypes.NUMBER, location=OpenApiParameter.QUERY, required=False),
            OpenApiParameter(name='amount_max', type=OpenApiTypes.NUMBER, location=OpenApiParameter.QUERY, required=False),
        ],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.BINARY,
                description='Export file in CSV or JSON format.',
            ),
            400: ErrorDetailSerializer,
        },
    )
    def get(self, request):
        export_format = (
            request.query_params.get('format')
            or request.query_params.get('file_format')
            or 'csv'
        ).lower()

        if export_format not in ('csv', 'json'):
            return JsonResponse(
                {'detail': 'format must be "csv" or "json".'},
                status=400
            )

        qs = scoped_transactions(request.user).order_by('-date')

        # reuse the same filter class so ?date_from= etc. work here too
        filtered = TransactionFilter(request.query_params, queryset=qs).qs

        if export_format == 'csv':
            return self._export_csv(filtered)
        return self._export_json(filtered)

    def _export_csv(self, queryset):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="transactions.csv"'

        writer = csv.writer(response)
        writer.writerow(['id', 'date', 'type', 'amount', 'category', 'notes', 'created_by'])

        for txn in queryset:
            writer.writerow([
                txn.id,
                txn.date.isoformat(),
                txn.transaction_type,
                txn.amount,
                txn.category.name if txn.category else '',
                txn.notes,
                txn.user.username,
            ])

        return response

    def _export_json(self, queryset):
        data = []
        for txn in queryset:
            data.append({
                'id': txn.id,
                'date': txn.date,
                'type': txn.transaction_type,
                'amount': txn.amount,
                'category': txn.category.name if txn.category else None,
                'notes': txn.notes,
                'created_by': txn.user.username,
                'created_at': txn.created_at.isoformat(),
            })

        response = HttpResponse(
            json.dumps(data, cls=DecimalEncoder, indent=2),
            content_type='application/json'
        )
        response['Content-Disposition'] = 'attachment; filename="transactions.json"'
        return response
