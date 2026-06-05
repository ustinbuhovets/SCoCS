from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Main site
    path('', include('zoo.urls')),
    path('', include('pages.urls')),

    # Accounts
    path('accounts/', include('accounts.urls')),

    # API
    path('api/', include('api.urls')),

    # Parallel/Async demo (bonus)
    path('parallel/', include('parallel.urls')),
]

urlpatterns += [
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Custom admin site titles
admin.site.site_header = '🦁 Зоопарк — Администрирование'
admin.site.site_title = 'Зоопарк'
admin.site.index_title = 'Панель управления'
