
# Importar los formularios de Django.
from django import forms
# Importar el formulario de creación de usuarios.
from django.contrib.auth.forms import UserCreationForm
# Importar el modelo de usuario configurado en Django.
from django.contrib.auth import get_user_model
# Importar las transacciones para guardar los datos de forma segura.
from django.db import transaction
# Importar los modelos de perfil y mascota.
from .models import Perfil, Mascota

# Obtener el modelo de usuario del proyecto.
Usuario = get_user_model()


# Definir el formulario de registro.
class RegistroForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=150,
        min_length=2,
        label="Nombre",
        error_messages={
            "min_length": "El nombre debe tener al menos 2 letras."
        }
    )
    last_name = forms.CharField(max_length=150, label="Apellidos")
    email = forms.EmailField(label="Correo electrónico")
    telefono = forms.CharField(max_length=15, label="Teléfono")
    direccion = forms.CharField(max_length=200, label="Dirección")
    barrio = forms.CharField(max_length=80, label="Barrio")

    class Meta:
        model = Usuario
        fields = ("username", "first_name", "last_name", "email")

    # Validar que el correo no esté registrado.
    def clean_email(self):
        email = self.cleaned_data["email"].strip()

        if Usuario.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Este correo electrónico ya está registrado."
            )

        return email

    # Validar que el teléfono tenga solamente caracteres permitidos.
    def clean_telefono(self):
        telefono = self.cleaned_data["telefono"].strip()
        digitos = "".join(caracter for caracter in telefono if caracter.isdigit())

        if not all(caracter.isdigit() or caracter in "+- ()" for caracter in telefono):
            raise forms.ValidationError(
                "El teléfono contiene caracteres no válidos."
            )

        if len(digitos) < 7 or len(digitos) > 15:
            raise forms.ValidationError(
                "El teléfono debe tener entre 7 y 15 dígitos."
            )

        return telefono

    # Guardar el usuario y su perfil.
    @transaction.atomic
    def save(self):
        usuario = super().save(commit=False)
        usuario.first_name = self.cleaned_data["first_name"]
        usuario.last_name = self.cleaned_data["last_name"]
        usuario.email = self.cleaned_data["email"]
        usuario.save()

        # Crear el perfil con los datos adicionales.
        Perfil.objects.create(
            usuario=usuario,
            telefono=self.cleaned_data["telefono"],
            direccion=self.cleaned_data["direccion"],
            barrio=self.cleaned_data["barrio"],
        )

        return usuario


# Definir el formulario para registrar mascotas.
class MascotaForm(forms.ModelForm):
    class Meta:
        model = Mascota
        fields = ("nombre", "especie", "raza", "edad_anios")
        labels = {
            "nombre": "Nombre de la mascota",
            "especie": "Especie",
            "raza": "Raza",
            "edad_anios": "Edad en años",
        }
