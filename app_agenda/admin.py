
from django.contrib import admin
from .models import Cita


# Administrar las citas de los clientes.
@admin.register(Cita)
class CitaAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "cliente",
        "mascota",
        "servicio",
        "fecha_hora",
        "estado",
    )
    list_filter = ("estado", "fecha_hora")
    search_fields = (
        "cliente__username",
        "mascota__nombre",
        "servicio__nombre",
    )
    list_editable = ("estado",)
    ordering = ("-fecha_hora",)
