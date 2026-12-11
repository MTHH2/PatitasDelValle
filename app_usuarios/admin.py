
from django.contrib import admin
from .models import Perfil, Mascota


# Administrar los perfiles de los usuarios.
@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ("id", "usuario", "telefono", "direccion", "barrio")
    search_fields = ("usuario__username", "telefono", "barrio")


# Administrar las mascotas registradas.
@admin.register(Mascota)
class MascotaAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "especie", "raza", "edad_anios", "propietario")
    list_filter = ("especie",)
    search_fields = ("nombre", "raza", "propietario__username")
