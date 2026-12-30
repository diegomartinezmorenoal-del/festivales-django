from django.conf import settings
from django.contrib import admin
from django.urls import path, re_path, include
from django.views.static import serve

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    path('o/', include('oauth2_provider.urls', namespace='oauth2_provider')),
    path('', include('gestion.urls')),
    # Sirve los archivos estáticos
    re_path(r'^static/(?P<path>.*)$', serve,
            {'document_root': settings.BASE_DIR / 'gestion' / 'static'}), 
    # Sirve los archivos subidos (media) aunque DEBUG sea False
    re_path(r'^media/(?P<path>.*)$', serve,
            {'document_root': settings.MEDIA_ROOT}),
]
handler400 = 'gestion.views.error_400'
handler403 = 'gestion.views.error_403'
handler404 = 'gestion.views.error_404'
handler500 = 'gestion.views.error_500'