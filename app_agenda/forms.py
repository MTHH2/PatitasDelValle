
from datetime import timedelta

from django import forms
from django.utils import timezone

from app_usuarios.models import Mascota
from .models import Cita


class CitaForm(forms.ModelForm):
    class Meta:
        model = Cita
        fields = ["mascota", "fecha_hora", "observaciones"]
        widgets = {
            "fecha_hora": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M"
            ),
            "observaciones": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Indicaciones adicionales (opcional)"
            }),
        }

    def __init__(self, *args, **kwargs):
        self.usuario = kwargs.pop("usuario")
        self.servicio = kwargs.pop("servicio")
        super().__init__(*args, **kwargs)

        self.fields["mascota"].queryset = Mascota.objects.filter(
            propietario=self.usuario
        )
        self.fields["fecha_hora"].input_formats = ["%Y-%m-%dT%H:%M"]

    def clean(self):
        datos = super().clean()
        fecha_hora = datos.get("fecha_hora")

        if not fecha_hora:
            return datos

        fecha_local = timezone.localtime(fecha_hora)

        if fecha_hora < timezone.now() + timedelta(hours=1):
            self.add_error("fecha_hora", "Debes reservar con al menos una hora de anticipación.")

        if fecha_local.weekday() == 6:
            self.add_error("fecha_hora", "No se reciben citas los domingos.")

        if fecha_local.hour < 8 or fecha_local.hour >= 17:
            self.add_error("fecha_hora", "El horario de atención es de 8:00 a. m. a 5:00 p. m.")

        if fecha_local.minute not in [0, 30] or fecha_local.second != 0:
            self.add_error("fecha_hora", "Las citas deben comenzar en una hora exacta o media hora.")

        hora_fin = fecha_local + timedelta(minutes=self.servicio.duracion_minutos)

        if hora_fin.hour > 17 or (hora_fin.hour == 17 and hora_fin.minute > 0):
            self.add_error("fecha_hora", "La duración del servicio supera el horario de atención.")

        citas_existentes = Cita.objects.filter(
            estado__in=["SOLICITADA", "CONFIRMADA"]
        ).exclude(pk=self.instance.pk).select_related("servicio")

        for cita in citas_existentes:
            inicio_existente = cita.fecha_hora
            fin_existente = inicio_existente + timedelta(
                minutes=cita.servicio.duracion_minutos
            )

            if fecha_hora < fin_existente and hora_fin > inicio_existente:
                self.add_error("fecha_hora", "Ese horario ya está ocupado. Selecciona otro.")
                break

        return datos
