
# Importar la función para definir las rutas.
from django.urls import path

# Importar las vistas del catálogo.
from . import views

# Registrar las rutas disponibles.
urlpatterns = [
    # Mostrar todos los productos.
    path("", views.lista_productos, name="catalogo"),

    # Mostrar el detalle de un producto.
    path("producto/<int:producto_id>/", views.detalle_producto, name="detalle_producto"),

    # Mostrar los servicios disponibles.
    path("servicios/", views.lista_servicios, name="servicios"),
]
