
# Importar las herramientas de Django para crear y validar formularios.
from django import forms

# Importar el modelo de pedidos.
from .models import Pedido


# Definir el formulario para confirmar una compra.
class ConfirmarPedidoForm(forms.ModelForm):

    # Configurar los campos que se mostrarán en el formulario.
    class Meta:
        # Indicar que el formulario utilizará el modelo Pedido.
        model = Pedido

        # Solicitar los datos necesarios para completar la compra.
        fields = ["direccion_entrega", "metodo_pago", "notas"]

        # Configurar la apariencia de los campos HTML.
        widgets = {
            # Mostrar un campo de texto para la dirección de entrega.
            "direccion_entrega": forms.TextInput(attrs={
                "placeholder": "Dirección completa de entrega"
            }),

            # Mostrar las opciones de pago disponibles.
            "metodo_pago": forms.Select(),

            # Permitir escribir indicaciones adicionales.
            "notas": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Indicaciones adicionales (opcional)"
            }),
        }

    # Recibir información sobre si la compra contiene productos.
    def __init__(self, *args, requiere_direccion=True, **kwargs):

        # Inicializar el formulario original de Django.
        super().__init__(*args, **kwargs)

        # Guardar si el pedido necesita una dirección de entrega.
        self.requiere_direccion = requiere_direccion

        # Exigir dirección solamente cuando se compren productos.
        # Las reservas de servicios no necesitan dirección de entrega.
        self.fields["direccion_entrega"].required = requiere_direccion

    # Validar la dirección antes de registrar el pedido.
    def clean_direccion_entrega(self):

        # Obtener la dirección y eliminar espacios innecesarios.
        direccion = (
            self.cleaned_data.get("direccion_entrega") or ""
        ).strip()

        # Permitir una dirección vacía cuando solo se pagan servicios.
        if not direccion:
            return ""

        # Comprobar que la dirección tenga una longitud adecuada.
        if len(direccion) < 8:
            raise forms.ValidationError(
                "La dirección debe tener al menos 8 caracteres."
            )

        # Retornar la dirección cuando cumple la validación.
        return direccion
