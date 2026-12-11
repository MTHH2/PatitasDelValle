
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views
from app_catalogo import views as catalogo_views


urlpatterns = [
    path('admin/cargar-ejemplos/', catalogo_views.cargar_ejemplos, name='cargar_ejemplos'),
    path('admin/', admin.site.urls),
    path('', include('app_usuarios.urls')),
    path('catalogo/', include('app_catalogo.urls')),
    path('tienda/', include('app_pedidos.urls')),
    path('agenda/', include('app_agenda.urls')),
]


handler403 = views.error_403
handler404 = views.error_404
handler500 = views.error_500

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
