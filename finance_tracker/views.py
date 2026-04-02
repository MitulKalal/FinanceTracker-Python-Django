from django.shortcuts import render
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response


def api_docs(request):
    return render(request, 'api_docs.html')


class HealthCheckView(APIView):
    """Quick endpoint to confirm the server is up."""
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({'status': 'ok'})
