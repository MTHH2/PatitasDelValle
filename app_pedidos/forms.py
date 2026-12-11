
from django import forms

from .models import Pedido


class ConfirmarPedidoForm(forms.ModelForm):
    class Meta:
        model = Pedido
        fields = ["direccion_entrega", "metodo_pago", "notas"]
        widgets = {
            "direccion_entrega": forms.TextInput(attrs={
                "placeholder": "Dirección completa de entrega"
            }),
            "metodo_pago": forms.Select(),
            "notas": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Indicaciones adicionales (opcional)"
            }),
        }

    # Validar la dirección de entrega.
    def clean_direccion_entrega(self):
        direccion = self.cleaned_data["direccion_entrega"].strip()

        if len(direccion) < 8:
            raise forms.ValidationError(
                "La dirección debe tener al menos 8 caracteres."
            )

        return direccion
