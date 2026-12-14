
# Importar timedelta para calcular anticipaciones y duración de las citas.
from datetime import timedelta

# Importar las herramientas de Django para crear y validar formularios.
from django import forms

# Importar las herramientas para trabajar con fechas y horas.
from django.utils import timezone

# Importar el modelo de mascotas.
from app_usuarios.models import Mascota

# Importar el modelo de citas.
from .models import Cita


# Crear el formulario para reservar una cita.
class CitaForm(forms.ModelForm):

    # Configurar los campos que aparecerán en el formulario.
    class Meta:
        # Indicar que el formulario utiliza el modelo Cita.
        model = Cita

        # Mostrar únicamente los campos necesarios para reservar.
        fields = ["mascota", "fecha_hora", "observaciones"]

        # Configurar la apariencia de los campos HTML.
        widgets = {
            # Permitir seleccionar fecha y hora desde el navegador.
            "fecha_hora": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M"
            ),

            # Mostrar un área de texto para las observaciones.
            "observaciones": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Indicaciones adicionales (opcional)"
            }),
        }

    # Recibir el usuario y el servicio para validar la reserva.
    def __init__(self, *args, **kwargs):
        # Obtener el usuario que está realizando la reserva.
        self.usuario = kwargs.pop("usuario")

        # Obtener el servicio seleccionado.
        self.servicio = kwargs.pop("servicio")

        # Inicializar el formulario de Django.
        super().__init__(*args, **kwargs)

        # Mostrar únicamente las mascotas pertenecientes al usuario.
        self.fields["mascota"].queryset = Mascota.objects.filter(
            propietario=self.usuario
        )

        # Definir el formato de fecha y hora aceptado.
        self.fields["fecha_hora"].input_formats = ["%Y-%m-%dT%H:%M"]

    # Validar los datos generales antes de guardar la cita.
    def clean(self):
        # Obtener los datos que ya fueron validados individualmente.
        datos = super().clean()

        # Obtener la fecha y hora seleccionadas.
        fecha_hora = datos.get("fecha_hora")

        # Detener las validaciones si no se ingresó una fecha válida.
        if not fecha_hora:
            return datos

        # Validar que la duración del servicio sea un número positivo.
        duracion = self.servicio.duracion_minutos

        if not isinstance(duracion, int) or duracion <= 0:
            self.add_error(
                "fecha_hora",
                "La duración del servicio debe ser mayor que cero."
            )
            return datos

        # Convertir la fecha a la zona horaria local.
        fecha_local = timezone.localtime(fecha_hora)

        # Exigir que la reserva se realice con una hora de anticipación.
        if fecha_hora < timezone.now() + timedelta(hours=1):
            self.add_error(
                "fecha_hora",
                "Debes reservar con al menos una hora de anticipación."
            )

        # Impedir que se programen citas los domingos.
        if fecha_local.weekday() == 6:
            self.add_error(
                "fecha_hora",
                "No se reciben citas los domingos."
            )

        # Comprobar que la cita comience dentro del horario de atención.
        if fecha_local.hour < 8 or fecha_local.hour >= 17:
            self.add_error(
                "fecha_hora",
                "El horario de atención es de 8:00 a. m. a 5:00 p. m."
            )

        # Permitir únicamente horas exactas o medias horas.
        if fecha_local.minute not in [0, 30] or fecha_local.second != 0:
            self.add_error(
                "fecha_hora",
                "Las citas deben comenzar en una hora exacta o media hora."
            )

        # Calcular la hora de finalización utilizando la duración validada.
        hora_fin = fecha_local + timedelta(minutes=duracion)

        # Comprobar que el servicio termine antes o exactamente a las 5:00 p. m.
        if hora_fin.hour > 17 or (
            hora_fin.hour == 17 and hora_fin.minute > 0
        ):
            self.add_error(
                "fecha_hora",
                "La duración del servicio supera el horario de atención."
            )

        # Consultar las citas que pueden ocupar un horario.
        citas_existentes = Cita.objects.filter(
            estado__in=["SOLICITADA", "CONFIRMADA"]
        ).exclude(
            pk=self.instance.pk
        ).select_related("servicio")

        # Revisar si alguna cita existente coincide con el horario solicitado.
        for cita in citas_existentes:

            # Obtener la hora de inicio de la cita existente.
            inicio_existente = cita.fecha_hora

            # Obtener la hora de finalización de la cita existente.
            fin_existente = inicio_existente + timedelta(
                minutes=cita.servicio.duracion_minutos
            )

            # Comprobar si los horarios se cruzan.
            if fecha_hora < fin_existente and hora_fin > inicio_existente:
                self.add_error(
                    "fecha_hora",
                    "Ese horario ya está ocupado. Selecciona otro."
                )
                break

        # Retornar los datos después de completar las validaciones.
        return datos
