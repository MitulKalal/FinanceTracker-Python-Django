from django.urls import path
from . import views

urlpatterns = [
    path('export/', views.ExportView.as_view(), name='transaction-export'),

    path('', views.TransactionListCreateView.as_view(), name='transaction-list'),
    path('<int:pk>/', views.TransactionDetailView.as_view(), name='transaction-detail'),

    path('categories/', views.CategoryListCreateView.as_view(), name='category-list'),
    path('categories/<int:pk>/', views.CategoryDetailView.as_view(), name='category-detail'),
]