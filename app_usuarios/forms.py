
# Importar las herramientas para crear formularios.
from django import forms

# Importar el formulario de creación de usuarios.
from django.contrib.auth.forms import UserCreationForm

# Importar el modelo de usuario configurado en el proyecto.
from django.contrib.auth import get_user_model

# Importar las transacciones para guardar los datos de forma segura.
from django.db import transaction

# Importar los modelos de perfil y mascota.
from .models import Perfil, Mascota

# Obtener el modelo de usuario del proyecto.
Usuario = get_user_model()


# Definir el formulario para registrar nuevos usuarios.
class RegistroForm(UserCreationForm):

    # Solicitar el nombre y validar que tenga al menos dos caracteres.
    first_name = forms.CharField(
        max_length=150,
        min_length=2,
        label="Nombre",
        error_messages={
            "min_length": "El nombre debe tener al menos 2 letras."
        }
    )

    # Solicitar los apellidos del usuario.
    last_name = forms.CharField(max_length=150, label="Apellidos")

    # Solicitar un correo electrónico válido.
    email = forms.EmailField(label="Correo electrónico")

    # Solicitar los datos de contacto y ubicación.
    telefono = forms.CharField(max_length=15, label="Teléfono")
    direccion = forms.CharField(max_length=200, label="Dirección")
    barrio = forms.CharField(max_length=80, label="Barrio")

    # Configurar el modelo y los campos principales del registro.
    class Meta:
        model = Usuario
        fields = ("username", "first_name", "last_name", "email")

    # Validar que el correo no esté registrado por otro usuario.
    def clean_email(self):
        # Obtener el correo y eliminar espacios innecesarios.
        email = self.cleaned_data["email"].strip()

        # Buscar si ya existe una cuenta con ese correo.
        if Usuario.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Este correo electrónico ya está registrado."
            )

        # Retornar el correo cuando no está registrado.
        return email

    # Validar que el teléfono contenga únicamente caracteres permitidos.
    def clean_telefono(self):
        # Obtener el teléfono ingresado.
        telefono = self.cleaned_data["telefono"].strip()

        # Extraer únicamente los dígitos para contar el número.
        digitos = "".join(
            caracter for caracter in telefono
            if caracter.isdigit()
        )

        # Comprobar que no existan letras ni símbolos no permitidos.
        if not all(
            caracter.isdigit() or caracter in "+- ()"
            for caracter in telefono
        ):
            raise forms.ValidationError(
                "El teléfono contiene caracteres no válidos."
            )

        # Comprobar que el número tenga una longitud adecuada.
        if len(digitos) < 7 or len(digitos) > 15:
            raise forms.ValidationError(
                "El teléfono debe tener entre 7 y 15 dígitos."
            )

        # Retornar el teléfono cuando cumple las validaciones.
        return telefono

    # Validar que la dirección tenga información válida.
    def clean_direccion(self):
        # Obtener la dirección y eliminar espacios innecesarios.
        direccion = self.cleaned_data["direccion"].strip()

        # Comprobar que tenga una longitud mínima.
        if len(direccion) < 5:
            raise forms.ValidationError(
                "La dirección debe tener al menos 5 caracteres."
            )

        # Comprobar que contenga letras.
        if not any(caracter.isalpha() for caracter in direccion):
            raise forms.ValidationError(
                "Ingresa una dirección válida."
            )

        # Comprobar que incluya al menos un número.
        if not any(caracter.isdigit() for caracter in direccion):
            raise forms.ValidationError(
                "La dirección debe incluir un número."
            )

        # Retornar la dirección cuando cumple las validaciones.
        return direccion

    # Validar que el barrio tenga un nombre válido.
    def clean_barrio(self):
        # Obtener el barrio y eliminar espacios innecesarios.
        barrio = self.cleaned_data["barrio"].strip()

        # Comprobar que tenga una longitud mínima.
        if len(barrio) < 3:
            raise forms.ValidationError(
                "El barrio debe tener al menos 3 caracteres."
            )

        # Comprobar que solo contenga caracteres permitidos.
        if not all(
            caracter.isalpha() or caracter.isspace()
            or caracter.isdigit() or caracter in "-'"
            for caracter in barrio
        ):
            raise forms.ValidationError(
                "El barrio contiene caracteres no válidos."
            )

        # Comprobar que contenga al menos una letra.
        if not any(caracter.isalpha() for caracter in barrio):
            raise forms.ValidationError(
                "Ingresa un nombre de barrio válido."
            )

        # Retornar el barrio cuando cumple las validaciones.
        return barrio

    # Guardar el usuario y su perfil dentro de una transacción.
    @transaction.atomic
    def save(self):
        # Preparar el usuario con los datos del formulario.
        usuario = super().save(commit=False)

        # Asignar los datos personales.
        usuario.first_name = self.cleaned_data["first_name"]
        usuario.last_name = self.cleaned_data["last_name"]
        usuario.email = self.cleaned_data["email"]

        # Mantener la cuenta inactiva hasta verificar el correo.
        usuario.is_active = False

        # Guardar el usuario en la base de datos.
        usuario.save()

        # Crear el perfil con los datos adicionales del registro.
        Perfil.objects.create(
            usuario=usuario,
            telefono=self.cleaned_data["telefono"],
            direccion=self.cleaned_data["direccion"],
            barrio=self.cleaned_data["barrio"],
        )

        # Retornar el usuario creado.
        return usuario


# Definir el formulario para registrar y modificar mascotas.
class MascotaForm(forms.ModelForm):

    # Configurar los campos que se mostrarán en el formulario.
    class Meta:
        model = Mascota
        fields = ("nombre", "especie", "raza", "edad_anios")

        # Mostrar nombres más claros para el usuario.
        labels = {
            "nombre": "Nombre de la mascota",
            "especie": "Especie",
            "raza": "Raza",
            "edad_anios": "Edad en años",
        }

        # Configurar el campo de edad como un número no negativo.
        widgets = {
            "edad_anios": forms.NumberInput(attrs={
                "min": "0",
                "step": "1"
            }),
        }

    # Validar la edad antes de guardar la mascota.
    def clean_edad_anios(self):
        # Obtener la edad ingresada en el formulario.
        edad = self.cleaned_data["edad_anios"]

        # Impedir que se registren edades negativas.
        if edad < 0:
            raise forms.ValidationError(
                "La edad de la mascota no puede ser negativa."
            )

        # Retornar la edad cuando cumple la validación.
        return edad
