
from django.contrib import admin
from .models import Pedido, DetallePedido


# Mostrar los productos de cada pedido.
class DetallePedidoInline(admin.TabularInline):
    model = DetallePedido
    extra = 0
    readonly_fields = ("nombre_producto", "precio_unitario", "cantidad")


# Administrar los pedidos de los clientes.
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
        "direccion_entrega",
    )
    list_editable = ("estado",)
    readonly_fields = ("creado_en", "total")
    inlines = [DetallePedidoInline]
    ordering = ("-creado_en",)
