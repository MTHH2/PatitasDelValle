from django.contrib import admin
from django.utils.html import format_html
from .models import Categoria, Producto, Servicio
from .forms import ProductoForm, ServicioForm


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "descripcion")
    search_fields = ("nombre",)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    form = ProductoForm
    list_display = (
        "id",
        "nombre",
        "categoria",
        "precio",
        "stock",
        "alerta_stock",
        "disponible",
    )
    list_filter = ("categoria", "disponible")
    search_fields = ("nombre", "descripcion", "categoria__nombre")
    list_editable = ("precio", "stock", "disponible")

    @admin.display(description="Inventario")
    def alerta_stock(self, obj):
        if obj.stock <= 5:
            return format_html(
                '<span style="color: #dc3545; font-weight: bold;">Stock bajo</span>'
            )

        return format_html(
            '<span style="color: #198754;">Disponible</span>'
        )


@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin):
    form = ServicioForm
    list_display = (
        "id",
        "nombre",
        "tipo",
        "precio",
        "duracion_minutos",
        "activo",
    )
    list_filter = ("tipo", "activo")
    search_fields = ("nombre", "descripcion")
    list_editable = ("precio", "activo")