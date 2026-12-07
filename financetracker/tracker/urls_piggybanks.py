from django.urls import path
from tracker.views import piggybank_views

urlpatterns = [
    path('', piggybank_views.piggybank_list, name='piggybank_list'),
    path('add/', piggybank_views.piggybank_add, name='piggybank_add'),
    path('<int:pk>/', piggybank_views.piggybank_detail, name='piggybank_detail'),
    path('<int:pk>/edit/', piggybank_views.piggybank_edit, name='piggybank_edit'),
    path('<int:pk>/delete/', piggybank_views.piggybank_delete, name='piggybank_delete'),
    path('<int:pk>/contribute/', piggybank_views.piggybank_contribute, name='piggybank_contribute'),
]

