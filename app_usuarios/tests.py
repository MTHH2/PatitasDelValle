
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from unittest.mock import patch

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
        self.assertTrue(
            Usuario.objects.filter(username="clienteprueba").exists()
        )
        self.assertTrue(Perfil.objects.filter(usuario=usuario).exists())

        # Comprobar que la cuenta queda inactiva.
        self.assertFalse(usuario.is_active)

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

    @patch("app_usuarios.views.enviar_correo")
    def test_registro_envia_verificacion_y_no_inicia_sesion(
        self, enviar_correo_mock
    ):
        # Enviar los datos del registro.
        respuesta = self.client.post(
            reverse("registro"),
            data=self.datos_registro()
        )

        # Comprobar que se muestra la página de verificación.
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(
            respuesta,
            "usuarios/verificacion_pendiente.html"
        )

        # Consultar la cuenta creada.
        usuario = Usuario.objects.get(username="clienteprueba")

        # Comprobar que la cuenta permanece inactiva.
        self.assertFalse(usuario.is_active)

        # Comprobar que no se inició una sesión.
        self.assertFalse(respuesta.wsgi_request.user.is_authenticated)

        # Comprobar que se intentó enviar el correo.
        enviar_correo_mock.assert_called_once()

    @patch("app_usuarios.views.enviar_correo")
    def test_verificar_correo_activa_la_cuenta(self, enviar_correo_mock):
        # Crear una cuenta inactiva.
        usuario = Usuario.objects.create_user(
            username="pendiente",
            email="pendiente@correo.com",
            password="Prueba123!segura",
            is_active=False
        )

        # Preparar el identificador y el token.
        uid = urlsafe_base64_encode(force_bytes(usuario.pk))
        token = default_token_generator.make_token(usuario)

        # Abrir el enlace de verificación.
        respuesta = self.client.get(
            reverse(
                "verificar_correo",
                kwargs={"uidb64": uid, "token": token}
            )
        )

        # Comprobar que la cuenta fue activada.
        usuario.refresh_from_db()
        self.assertTrue(usuario.is_active)

        # Comprobar que se muestra el resultado correcto.
        self.assertTemplateUsed(
            respuesta,
            "usuarios/verificacion_resultado.html"
        )
        self.assertTrue(respuesta.context["verificado"])

        # Comprobar que se envió el correo de bienvenida.
        enviar_correo_mock.assert_called_once()

    def test_verificacion_rechaza_token_invalido(self):
        # Crear una cuenta inactiva.
        usuario = Usuario.objects.create_user(
            username="pendiente",
            email="pendiente@correo.com",
            password="Prueba123!segura",
            is_active=False
        )

        # Preparar un identificador con un token incorrecto.
        uid = urlsafe_base64_encode(force_bytes(usuario.pk))

        # Intentar verificar la cuenta con un token falso.
        respuesta = self.client.get(
            reverse(
                "verificar_correo",
                kwargs={"uidb64": uid, "token": "token-invalido"}
            )
        )

        # Comprobar que la cuenta sigue inactiva.
        usuario.refresh_from_db()
        self.assertFalse(usuario.is_active)
        self.assertFalse(respuesta.context["verificado"])

    def test_usuario_inactivo_no_puede_iniciar_sesion(self):
        # Crear una cuenta sin verificar.
        Usuario.objects.create_user(
            username="sinverificar",
            email="sinverificar@correo.com",
            password="Prueba123!segura",
            is_active=False
        )

        # Intentar iniciar sesión.
        respuesta = self.client.post(
            reverse("login"),
            {
                "username": "sinverificar",
                "password": "Prueba123!segura"
            }
        )

        # Comprobar que el acceso fue rechazado.
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(respuesta.wsgi_request.user.is_authenticated)

    @patch("app_usuarios.views.enviar_correo")
    def test_reenviar_verificacion_envia_otro_correo(
        self, enviar_correo_mock
    ):
        # Crear una cuenta pendiente de verificación.
        Usuario.objects.create_user(
            username="pendiente",
            email="pendiente@correo.com",
            password="Prueba123!segura",
            is_active=False
        )

        # Solicitar un nuevo enlace.
        respuesta = self.client.post(
            reverse("reenviar_verificacion"),
            {"email": "pendiente@correo.com"}
        )

        # Comprobar que se intentó enviar el correo.
        enviar_correo_mock.assert_called_once()
        self.assertRedirects(respuesta, reverse("login"))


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
