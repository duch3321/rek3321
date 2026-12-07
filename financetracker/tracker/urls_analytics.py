from django.urls import path
from tracker.views import analytics_views

urlpatterns = [
    path('', analytics_views.analytics, name='analytics'),
]

