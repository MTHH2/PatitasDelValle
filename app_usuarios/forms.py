
# Importar los formularios de Django.
from django import forms
# Importar el formulario de creación de usuarios.
from django.contrib.auth.forms import UserCreationForm
# Importar el modelo de usuario configurado en Django.
from django.contrib.auth import get_user_model
# Importar las transacciones para guardar los datos de forma segura.
from django.db import transaction
# Importar el modelo de perfil.
from .models import Perfil

# Obtener el modelo de usuario del proyecto.
Usuario = get_user_model()

# Definir el formulario de registro.
class RegistroForm(UserCreationForm):
    # Solicitar el nombre y exigir al menos dos caracteres.
    first_name = forms.CharField(max_length=150, min_length=2, label="Nombre", error_messages={"min_length": "El nombre debe tener al menos 2 letras."})
    # Solicitar los apellidos del cliente.
    last_name = forms.CharField(max_length=150, label="Apellidos")
    # Solicitar el correo electrónico.
    email = forms.EmailField(label="Correo electrónico")
    # Solicitar el teléfono.
    telefono = forms.CharField(max_length=15, label="Teléfono")
    # Solicitar la dirección.
    direccion = forms.CharField(max_length=200, label="Dirección")
    # Solicitar el barrio.
    barrio = forms.CharField(max_length=80, label="Barrio")

    # Configurar los campos del usuario.
    class Meta:
        # Indicar el modelo de usuario que se utilizará.
        model = Usuario
        # Definir los datos que se solicitarán.
        fields = ("username", "first_name", "last_name", "email")

    # Guardar el usuario y su perfil.
    @transaction.atomic
    def save(self):
        # Crear el usuario sin guardarlo todavía.
        usuario = super().save(commit=False)
        # Guardar el nombre.
        usuario.first_name = self.cleaned_data["first_name"]
        # Guardar los apellidos.
        usuario.last_name = self.cleaned_data["last_name"]
        # Guardar el correo electrónico.
        usuario.email = self.cleaned_data["email"]
        # Guardar el usuario en la base de datos.
        usuario.save()
        # Crear el perfil con los datos adicionales.
        Perfil.objects.create(
            # Relacionar el perfil con el usuario.
            usuario=usuario,
            # Guardar el teléfono.
            telefono=self.cleaned_data["telefono"],
            # Guardar la dirección.
            direccion=self.cleaned_data["direccion"],
            # Guardar el barrio.
            barrio=self.cleaned_data["barrio"],
        )
        # Devolver el usuario creado.
        return usuario
