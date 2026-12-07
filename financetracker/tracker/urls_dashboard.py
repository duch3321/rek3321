from django.urls import path
from tracker.views import dashboard_views

urlpatterns = [
    path('', dashboard_views.dashboard, name='dashboard'),
]

