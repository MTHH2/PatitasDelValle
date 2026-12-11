"""
URL configuration for pr_patitas project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""


# Importar el administrador de Django.
from django.contrib import admin

# Importar las funciones necesarias para configurar las rutas.
from django.urls import path, include

# Importar la configuración del proyecto.
from django.conf import settings

# Importar la función para servir archivos multimedia.
from django.conf.urls.static import static

# Registrar las rutas principales del proyecto.
urlpatterns = [
    # Acceder al panel administrativo de Django.
    path('admin/', admin.site.urls),

    # Conectar las rutas de usuarios con la página principal.
    path('', include('app_usuarios.urls')),

    # Conectar las rutas del catálogo.
    path('catalogo/', include('app_catalogo.urls')),

    # Conectar las rutas de pedidos y carrito.
    path('tienda/', include('app_pedidos.urls')),

    # Conectar las rutas de citas.
    path('agenda/', include('app_agenda.urls')),
]

# Habilitar los archivos multimedia durante el desarrollo.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
