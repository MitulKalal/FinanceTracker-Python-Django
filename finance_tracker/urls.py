from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from users.views import LoginView
from .views import api_docs, HealthCheckView
from transactions.views import ExportView

urlpatterns = [
    path('admin/', admin.site.urls),

    # docs & health
    path('', api_docs, name='api-docs'),
    path('api/health/', HealthCheckView.as_view(), name='health'),

    # auth
    path('api/auth/login/', LoginView.as_view(), name='login'),
    path('api/auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # export — defined here to bypass any include() caching issues
    path('api/transactions/export/', ExportView.as_view(), name='transaction-export'),

    # app routes
    path('api/users/', include('users.urls')),
    path('api/transactions/', include('transactions.urls')),
    path('api/analytics/', include('analytics.urls')),
]
