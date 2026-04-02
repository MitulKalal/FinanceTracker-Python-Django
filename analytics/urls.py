from django.urls import path
from . import views

urlpatterns = [
    path('overview/', views.OverviewView.as_view(), name='analytics-overview'),
    path('categories/', views.CategoryBreakdownView.as_view(), name='analytics-categories'),
    path('monthly/', views.MonthlyTotalsView.as_view(), name='analytics-monthly'),
    path('recent/', views.RecentActivityView.as_view(), name='analytics-recent'),
    path('yearly/', views.YearlySummaryView.as_view(), name='analytics-yearly'),
]
