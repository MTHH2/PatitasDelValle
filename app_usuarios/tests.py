
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from .models import Perfil, Mascota
from .forms import RegistroForm, MascotaForm

Usuario = get_user_model()


class RegistroTests(TestCase):

    def datos_registro(self):
        # Preparar los datos para registrar un usuario.
        return {
            "username": "clienteprueba",
            "first_name": "Pedro",
            "last_name": "Prueba",
            "email": "pedro@correo.com",
            "telefono": "3001234567",
            "direccion": "Calle 10 # 20-30",
            "barrio": "Centro",
            "password1": "Prueba123!segura",
            "password2": "Prueba123!segura",
        }

    def test_registro_crea_usuario_y_perfil(self):
        # Validar que el formulario permita registrar un usuario.
        formulario = RegistroForm(data=self.datos_registro())
        self.assertTrue(formulario.is_valid())

        # Guardar el usuario y consultar su perfil.
        usuario = formulario.save()
        self.assertTrue(Usuario.objects.filter(username="clienteprueba").exists())
        self.assertTrue(Perfil.objects.filter(usuario=usuario).exists())

    def test_registro_rechaza_correo_invalido(self):
        # Preparar un correo con formato incorrecto.
        datos = self.datos_registro()
        datos["email"] = "correo_invalido"

        # Validar que el formulario rechace el correo.
        formulario = RegistroForm(data=datos)
        self.assertFalse(formulario.is_valid())
        self.assertIn("email", formulario.errors)

    def test_registro_rechaza_telefono_con_letras(self):
        # Preparar un teléfono con caracteres no válidos.
        datos = self.datos_registro()
        datos["telefono"] = "abc123"

        # Validar que el formulario rechace el teléfono.
        formulario = RegistroForm(data=datos)
        self.assertFalse(formulario.is_valid())
        self.assertIn("telefono", formulario.errors)

    def test_registro_rechaza_correo_duplicado(self):
        # Crear un usuario con un correo ya registrado.
        Usuario.objects.create_user(
            username="usuarioexistente",
            email="pedro@correo.com",
            password="Prueba123!segura"
        )

        # Validar que no se permita repetir el correo.
        formulario = RegistroForm(data=self.datos_registro())
        self.assertFalse(formulario.is_valid())
        self.assertIn("email", formulario.errors)


class MascotaTests(TestCase):

    def setUp(self):
        # Crear un usuario para las pruebas de mascotas.
        self.usuario = Usuario.objects.create_user(
            username="dueno",
            password="Prueba123!segura"
        )

    def test_registrar_mascota(self):
        # Preparar los datos de la mascota.
        formulario = MascotaForm(data={
            "nombre": "Max",
            "especie": "PERRO",
            "raza": "Criollo",
            "edad_anios": 3,
        })

        # Validar y guardar la mascota.
        self.assertTrue(formulario.is_valid())
        mascota = formulario.save(commit=False)
        mascota.propietario = self.usuario
        mascota.save()

        # Comprobar que la mascota quedó registrada.
        self.assertEqual(Mascota.objects.count(), 1)
        self.assertEqual(mascota.propietario, self.usuario)

    def test_perfil_requiere_autenticacion(self):
        # Validar que un usuario sin iniciar sesión no acceda al perfil.
        respuesta = self.client.get(reverse("perfil"))
        self.assertEqual(respuesta.status_code, 302)
