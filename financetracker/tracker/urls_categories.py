from django.urls import path
from tracker.views import category_views

urlpatterns = [
    path('', category_views.category_list, name='category_list'),
    path('add/', category_views.category_add, name='category_add'),
    path('<int:pk>/edit/', category_views.category_edit, name='category_edit'),
    path('<int:pk>/delete/', category_views.category_delete, name='category_delete'),
]

