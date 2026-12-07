from django.urls import path
from tracker.views import settings_views

urlpatterns = [
    path('', settings_views.settings_view, name='settings'),
]

