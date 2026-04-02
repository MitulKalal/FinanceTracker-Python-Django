from django.urls import path
from . import views

urlpatterns = [
    path('', views.UserListView.as_view(), name='user-list'),
    path('register/', views.RegisterView.as_view(), name='user-register'),
    path('me/', views.MeView.as_view(), name='user-me'),
    path('<int:pk>/', views.UserDetailView.as_view(), name='user-detail'),
]
