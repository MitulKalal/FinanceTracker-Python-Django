from django.shortcuts import redirect
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from .schema import HealthCheckResponseSerializer


def api_docs(request):
    return redirect('swagger-ui')


class HealthCheckView(APIView):
    """Quick endpoint to confirm the server is up."""
    permission_classes = [AllowAny]

    @extend_schema(tags=['System'], summary='Health check', responses={200: HealthCheckResponseSerializer})
    def get(self, request):
        return Response({'status': 'ok'})
