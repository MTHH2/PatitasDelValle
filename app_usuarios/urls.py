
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

    # Verificar el correo y activar la cuenta.
    path(
        'usuarios/verificar-correo/<uidb64>/<token>/',
        views.verificar_correo,
        name='verificar_correo'
    ),

    # Solicitar nuevamente el correo de verificación.
    path(
        'usuarios/reenviar-verificacion/',
        views.reenviar_verificacion,
        name='reenviar_verificacion'
    ),

    # Mostrar el formulario para iniciar sesión.
    path('usuarios/login/', views.iniciar_sesion, name='login'),

    # Procesar el cierre de sesión.
    path('usuarios/logout/', views.cerrar_sesion, name='logout'),

    # Mostrar el perfil del usuario autenticado.
    path('usuarios/perfil/', views.perfil, name='perfil'),

    # Mostrar el formulario para registrar mascotas.
    path(
        'usuarios/mascotas/nueva/',
        views.nueva_mascota,
        name='nueva_mascota'
    ),
]
