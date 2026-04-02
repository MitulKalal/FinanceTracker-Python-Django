from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import OpenApiParameter, OpenApiTypes, extend_schema

from finance_tracker.schema import (
    CategoryBreakdownItemSerializer,
    ErrorDetailSerializer,
    MonthlyTotalsItemSerializer,
    OverviewResponseSerializer,
    RecentActivityResponseSerializer,
    YearlySummaryItemSerializer,
)
from transactions.serializers import TransactionSerializer
from users.permissions import IsAnalystOrAbove
from . import services


class OverviewView(APIView):
    """
    GET /api/analytics/overview/
    Everyone can see this — it's the main dashboard summary.
    """
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Analytics'],
        summary='Get overview metrics',
        responses={200: OverviewResponseSerializer},
    )
    def get(self, request):
        data = services.get_overview(request.user)
        return Response(data)


class CategoryBreakdownView(APIView):
    """
    GET /api/analytics/categories/?type=expense
    Analysts and above only.
    """
    permission_classes = [IsAnalystOrAbove]

    @extend_schema(
        tags=['Analytics'],
        summary='Get category breakdown',
        parameters=[
            OpenApiParameter(
                name='type',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                enum=['income', 'expense'],
                description='Optional transaction type filter.',
            ),
        ],
        responses={200: CategoryBreakdownItemSerializer(many=True), 400: ErrorDetailSerializer},
    )
    def get(self, request):
        txn_type = request.query_params.get('type')  # income | expense | None

        if txn_type and txn_type not in ('income', 'expense'):
            return Response({'detail': 'type must be "income" or "expense".'}, status=400)

        data = services.get_category_breakdown(request.user, transaction_type=txn_type)
        return Response(data)


class MonthlyTotalsView(APIView):
    """
    GET /api/analytics/monthly/?year=2024
    """
    permission_classes = [IsAnalystOrAbove]

    @extend_schema(
        tags=['Analytics'],
        summary='Get monthly totals',
        parameters=[
            OpenApiParameter(
                name='year',
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=False,
                description='Optional year filter.',
            ),
        ],
        responses={200: MonthlyTotalsItemSerializer(many=True), 400: ErrorDetailSerializer},
    )
    def get(self, request):
        year_param = request.query_params.get('year')
        year = None

        if year_param:
            try:
                year = int(year_param)
            except ValueError:
                return Response({'detail': 'year must be a valid integer.'}, status=400)

        data = services.get_monthly_totals(request.user, year=year)
        return Response(data)


class RecentActivityView(APIView):
    """
    GET /api/analytics/recent/?days=30
    Available to all authenticated users.
    """
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Analytics'],
        summary='Get recent activity',
        parameters=[
            OpenApiParameter(
                name='days',
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=False,
                description='Number of recent days to include. Must be between 1 and 365.',
            ),
        ],
        responses={200: RecentActivityResponseSerializer, 400: ErrorDetailSerializer},
    )
    def get(self, request):
        days_param = request.query_params.get('days', 30)

        try:
            days = int(days_param)
            if days < 1 or days > 365:
                raise ValueError
        except ValueError:
            return Response({'detail': 'days must be between 1 and 365.'}, status=400)

        result = services.get_recent_activity(request.user, days=days)

        # serialize the queryset before returning
        result['recent_transactions'] = TransactionSerializer(
            result['recent_transactions'], many=True
        ).data

        return Response(result)


class YearlySummaryView(APIView):
    """
    GET /api/analytics/yearly/
    Analyst+ only — this is more of an insight-level endpoint.
    """
    permission_classes = [IsAnalystOrAbove]

    @extend_schema(
        tags=['Analytics'],
        summary='Get yearly summary',
        responses={200: YearlySummaryItemSerializer(many=True)},
    )
    def get(self, request):
        data = services.get_yearly_summary(request.user)
        return Response(data)
