
# Importar la función para definir las rutas.
from django.urls import path

# Importar las vistas de la aplicación.
from . import views

# Registrar las rutas disponibles para los usuarios.
urlpatterns = [
    # Mostrar la página principal del proyecto.
    path('', views.inicio, name='inicio'),
]
