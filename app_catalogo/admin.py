
from django.contrib import admin
from .models import Categoria, Producto, Servicio


# Administrar las categorías de productos.
@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "descripcion")
    search_fields = ("nombre",)


# Administrar los productos y el inventario.
@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "categoria", "precio", "stock", "disponible")
    list_filter = ("categoria", "disponible")
    search_fields = ("nombre", "descripcion", "categoria__nombre")
    list_editable = ("precio", "stock", "disponible")


# Administrar los servicios disponibles.
@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "tipo", "precio", "duracion_minutos", "activo")
    list_filter = ("tipo", "activo")
    search_fields = ("nombre", "descripcion")
    list_editable = ("precio", "activo")
