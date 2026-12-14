
# Importar las herramientas de Django para crear y validar formularios.
from django import forms

# Importar los modelos que se utilizarán en los formularios.
from .models import Producto, Servicio


# Crear el formulario para registrar y modificar productos.
class ProductoForm(forms.ModelForm):

    # Configurar los campos que se mostrarán y su apariencia en HTML.
    class Meta:
        # Indicar que el formulario utilizará el modelo Producto.
        model = Producto

        # Incluir todos los campos definidos en el modelo.
        fields = "__all__"

        # Configurar los campos numéricos del formulario.
        widgets = {
            # Evitar que el navegador permita escribir precios negativos.
            "precio": forms.NumberInput(attrs={
                "min": "0.01",
                "step": "0.01"
            }),

            # Permitir que el inventario comience en cero, pero no sea negativo.
            "stock": forms.NumberInput(attrs={
                "min": "0",
                "step": "1"
            }),
        }

    # Validar el precio antes de guardar el producto.
    def clean_precio(self):
        # Obtener el precio ingresado en el formulario.
        precio = self.cleaned_data["precio"]

        # Comprobar que el precio sea mayor que cero.
        if precio <= 0:
            raise forms.ValidationError(
                "El precio debe ser mayor que cero."
            )

        # Retornar el precio cuando cumple la validación.
        return precio

    # Validar las unidades disponibles en el inventario.
    def clean_stock(self):
        # Obtener la cantidad ingresada por el usuario.
        stock = self.cleaned_data["stock"]

        # Comprobar que no se ingresen cantidades negativas.
        if stock < 0:
            raise forms.ValidationError(
                "El inventario no puede ser negativo."
            )

        # Retornar la cantidad cuando es válida.
        return stock


# Crear el formulario para registrar y modificar servicios.
class ServicioForm(forms.ModelForm):

    # Configurar los campos que se mostrarán y su apariencia en HTML.
    class Meta:
        # Indicar que el formulario utilizará el modelo Servicio.
        model = Servicio

        # Incluir todos los campos definidos en el modelo.
        fields = "__all__"

        # Configurar los campos numéricos del formulario.
        widgets = {
            # Establecer un precio mínimo mayor que cero.
            "precio": forms.NumberInput(attrs={
                "min": "0.01",
                "step": "0.01"
            }),

            # Establecer una duración mínima de un minuto.
            "duracion_minutos": forms.NumberInput(attrs={
                "min": "1",
                "step": "1"
            }),
        }

    # Validar el precio del servicio.
    def clean_precio(self):
        # Obtener el precio ingresado.
        precio = self.cleaned_data["precio"]

        # Impedir que se registren servicios gratuitos o con precios negativos.
        if precio <= 0:
            raise forms.ValidationError(
                "El precio debe ser mayor que cero."
            )

        # Retornar el precio cuando es válido.
        return precio

    # Validar la duración del servicio.
    def clean_duracion_minutos(self):
        # Obtener la duración ingresada.
        duracion = self.cleaned_data["duracion_minutos"]

        # Impedir duraciones iguales o menores que cero.
        if duracion <= 0:
            raise forms.ValidationError(
                "La duración debe ser mayor que cero."
            )

        # Retornar la duración cuando es válida.
        return duracion
