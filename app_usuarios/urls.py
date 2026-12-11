
# Importar la función para definir las rutas.
from django.urls import path

# Importar las vistas de la aplicación.
from . import views

# Registrar las rutas disponibles para los usuarios.
urlpatterns = [
    # Mostrar la página principal del proyecto.
    path('', views.inicio, name='inicio'),
    # Mostrar el formulario para registrar usuarios.
    path('usuarios/registro/', views.registro, name='registro'),
    # Mostrar el formulario para iniciar sesión.
    path('usuarios/login/', views.iniciar_sesion, name='login'),
    # Procesar el cierre de sesión.
    path('usuarios/logout/', views.cerrar_sesion, name='logout'),
]
