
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
