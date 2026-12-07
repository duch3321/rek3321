from django.contrib import admin
from django.http import HttpResponse
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect


def healthz(_request):
    return HttpResponse('ok', content_type='text/plain')


urlpatterns = [
    path('', lambda request: redirect('dashboard') if request.user.is_authenticated else redirect('login'), name='root'),
    path('healthz/', healthz, name='healthz'),
    path('admin/', admin.site.urls),
    path('auth/', include('tracker.urls_auth')),
    path('dashboard/', include('tracker.urls_dashboard')),
    path('transactions/', include('tracker.urls_transactions')),
    path('categories/', include('tracker.urls_categories')),
    path('piggybanks/', include('tracker.urls_piggybanks')),
    path('analytics/', include('tracker.urls_analytics')),
    path('settings/', include('tracker.urls_settings')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
