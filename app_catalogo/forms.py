from django import forms
from .models import Producto, Servicio


class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = "__all__"

    def clean_precio(self):
        precio = self.cleaned_data["precio"]

        if precio <= 0:
            raise forms.ValidationError("El precio debe ser mayor que cero.")

        return precio


class ServicioForm(forms.ModelForm):
    class Meta:
        model = Servicio
        fields = "__all__"

    def clean_precio(self):
        precio = self.cleaned_data["precio"]

        if precio <= 0:
            raise forms.ValidationError("El precio debe ser mayor que cero.")

        return precio

    def clean_duracion_minutos(self):
        duracion = self.cleaned_data["duracion_minutos"]

        if duracion <= 0:
            raise forms.ValidationError("La duración debe ser mayor que cero.")

        return duracion