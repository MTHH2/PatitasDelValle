# Importar la configuración de usuarios de Django.
from django.conf import settings  # Permitir relacionar las citas con los usuarios.

# Importar las herramientas para crear modelos.
from django.db import models  # Permitir definir campos y relaciones.

# Importar el modelo de servicios del catálogo.
from app_catalogo.models import Servicio  # Permitir relacionar cada cita con un servicio.

# Importar el modelo de mascotas.
from app_usuarios.models import Mascota  # Permitir relacionar cada cita con una mascota.

# Definir las citas solicitadas por los clientes.
class Cita(models.Model):
    # Establecer los estados posibles de una cita.
    ESTADOS = [
        ("SOLICITADA", "Solicitada"),  # Indicar que la cita fue solicitada.
        ("CONFIRMADA", "Confirmada"),  # Indicar que la cita fue confirmada.
        ("REALIZADA", "Realizada"),  # Indicar que la cita fue realizada.
        ("CANCELADA", "Cancelada"),  # Indicar que la cita fue cancelada.
    ]

    cliente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="citas")  # Relacionar la cita con el cliente.
    mascota = models.ForeignKey(Mascota, on_delete=models.CASCADE)  # Relacionar la cita con la mascota.
    servicio = models.ForeignKey(Servicio, on_delete=models.PROTECT)  # Relacionar la cita con el servicio solicitado.
    fecha_hora = models.DateTimeField(verbose_name="Fecha y hora")  # Guardar la fecha y hora de la cita.
    estado = models.CharField(max_length=10, choices=ESTADOS, default="SOLICITADA")  # Guardar el estado actual de la cita.
    observaciones = models.CharField(max_length=200, blank=True)  # Guardar observaciones opcionales.
    creada_en = models.DateTimeField(auto_now_add=True)  # Registrar cuándo se creó la cita.

    # Configurar el orden de las citas.
    class Meta:
        ordering = ["fecha_hora"]  # Mostrar primero las citas más próximas.

    # Mostrar el servicio, la mascota y la fecha de la cita.
    def __str__(self):
        return f"{self.servicio.nombre} - {self.mascota.nombre} - {self.fecha_hora:%d/%m/%Y %H:%M}"  # Devolver el resumen de la cita.