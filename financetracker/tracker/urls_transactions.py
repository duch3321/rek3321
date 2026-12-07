from django.urls import path
from tracker.views import transaction_views

urlpatterns = [
    path('', transaction_views.transaction_list, name='transaction_list'),
    path('add/', transaction_views.transaction_add, name='transaction_add'),
    path('<int:pk>/edit/', transaction_views.transaction_edit, name='transaction_edit'),
    path('<int:pk>/delete/', transaction_views.transaction_delete, name='transaction_delete'),
    path('recurring/', transaction_views.recurring_list, name='recurring_list'),
    path('recurring/add/', transaction_views.recurring_add, name='recurring_add'),
    path('recurring/<int:pk>/delete/', transaction_views.recurring_delete, name='recurring_delete'),
]

