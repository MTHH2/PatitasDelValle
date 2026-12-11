# Importar la configuración del usuario de Django.
from django.conf import settings

# Importar las herramientas para crear modelos.
from django.db import models

# Definir el perfil adicional del usuario.
class Perfil(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="perfil")  # Relacionar el perfil con un usuario.
    telefono = models.CharField(max_length=15, blank=True, verbose_name="Teléfono")  # Guardar el teléfono.
    direccion = models.CharField(max_length=200, blank=True, verbose_name="Dirección")  # Guardar la dirección.
    barrio = models.CharField(max_length=80, blank=True)  # Guardar el barrio.

    # Mostrar el usuario asociado.
    def __str__(self):
        return f"Perfil de {self.usuario.username}"  # Devolver el nombre del usuario.

# Definir las mascotas de los clientes.
class Mascota(models.Model):
    ESPECIES = [
        ("PERRO", "Perro"),  # Opción para perros.
        ("GATO", "Gato"),  # Opción para gatos.
        ("OTRA", "Otra"),  # Opción para otras especies.
    ]

    propietario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mascotas")  # Relacionar la mascota con su propietario.
    nombre = models.CharField(max_length=60)  # Guardar el nombre.
    especie = models.CharField(max_length=5, choices=ESPECIES, default="PERRO")  # Guardar la especie.
    raza = models.CharField(max_length=60, blank=True)  # Guardar la raza.
    edad_anios = models.PositiveSmallIntegerField(default=1, verbose_name="Edad (años)")  # Guardar la edad.

    # Mostrar el nombre y la especie.
    def __str__(self):
        return f"{self.nombre} ({self.get_especie_display()})"  # Devolver el nombre y la especie.