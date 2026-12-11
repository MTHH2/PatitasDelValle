from django.contrib import admin
from .models import Pedido, DetallePedido


class DetallePedidoInline(admin.TabularInline):
    model = DetallePedido
    extra = 0
    can_delete = False
    readonly_fields = (
        "producto",
        "nombre_producto",
        "precio_unitario",
        "cantidad",
    )


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "cliente",
        "creado_en",
        "estado",
        "metodo_pago",
        "total",
    )
    list_filter = ("estado", "metodo_pago", "creado_en")
    search_fields = (
        "cliente__username",
        "cliente__email",
        "direccion_entrega",
    )
    list_editable = ("estado",)
    readonly_fields = ("creado_en", "total")
    inlines = [DetallePedidoInline]
    ordering = ("-creado_en",)