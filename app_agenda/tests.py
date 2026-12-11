
from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.utils import timezone

from app_usuarios.models import Mascota
from app_catalogo.models import Servicio
from .models import Cita


Usuario = get_user_model()


class AgendaTests(TestCase):

    def setUp(self):
        # Crear los usuarios para las pruebas de agenda.
        self.usuario = Usuario.objects.create_user(
            username="cliente",
            password="Prueba123!segura"
        )

        self.otro_usuario = Usuario.objects.create_user(
            username="otrocliente",
            password="Prueba123!segura"
        )

        # Registrar las mascotas de cada usuario.
        self.mascota = Mascota.objects.create(
            propietario=self.usuario,
            nombre="Max",
            especie="PERRO",
            raza="Criollo",
            edad_anios=3
        )

        self.otra_mascota = Mascota.objects.create(
            propietario=self.otro_usuario,
            nombre="Luna",
            especie="GATO",
            raza="Criollo",
            edad_anios=2
        )

        # Crear un servicio activo para las citas.
        self.servicio = Servicio.objects.create(
            nombre="Baño y peluquería",
            tipo="PELUQUERIA",
            descripcion="Baño para mascotas",
            precio="40000.00",
            duracion_minutos=60,
            activo=True
        )

        # Iniciar sesión con el cliente.
        self.client.login(
            username="cliente",
            password="Prueba123!segura"
        )

    def fecha_futura(self, dias=2, hora=10, minuto=0):
        # Calcular una fecha futura que no sea domingo.
        fecha = timezone.localdate() + timedelta(days=dias)

        while fecha.weekday() == 6:
            fecha += timedelta(days=1)

        return fecha.strftime("%Y-%m-%d") + f"T{hora:02d}:{minuto:02d}"

    def test_mostrar_servicios_activos(self):
        # Consultar los servicios disponibles para agendar.
        respuesta = self.client.get(reverse("servicios_agenda"))

        # Validar que se muestre el servicio.
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Baño y peluquería")

    def test_agendar_cita_correctamente(self):
        # Enviar los datos para registrar una cita.
        respuesta = self.client.post(
            reverse("agendar_cita", args=[self.servicio.id]),
            {
                "mascota": self.mascota.id,
                "fecha_hora": self.fecha_futura(),
                "observaciones": "Baño general"
            }
        )

        # Validar que la cita quede registrada.
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(Cita.objects.count(), 1)

        cita = Cita.objects.first()
        self.assertEqual(cita.cliente, self.usuario)
        self.assertEqual(cita.mascota, self.mascota)
        self.assertEqual(cita.servicio, self.servicio)

    def test_no_agendar_cita_con_mascota_de_otro_usuario(self):
        # Intentar agendar con una mascota ajena.
        respuesta = self.client.post(
            reverse("agendar_cita", args=[self.servicio.id]),
            {
                "mascota": self.otra_mascota.id,
                "fecha_hora": self.fecha_futura(),
                "observaciones": ""
            }
        )

        # Validar que no se registre la cita.
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(Cita.objects.count(), 0)

    def test_rechazar_cita_en_domingo(self):
        # Calcular el siguiente domingo.
        fecha = timezone.localdate() + timedelta(days=2)

        while fecha.weekday() != 6:
            fecha += timedelta(days=1)

        # Intentar registrar una cita en domingo.
        respuesta = self.client.post(
            reverse("agendar_cita", args=[self.servicio.id]),
            {
                "mascota": self.mascota.id,
                "fecha_hora": fecha.strftime("%Y-%m-%d") + "T10:00",
                "observaciones": ""
            }
        )

        # Validar que el formulario rechace la fecha.
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(Cita.objects.count(), 0)
        self.assertContains(respuesta, "No se reciben citas los domingos.")

    def test_rechazar_cita_con_menos_de_una_hora(self):
        # Calcular una fecha con solo 30 minutos de anticipación.
        fecha = timezone.localtime(
            timezone.now() + timedelta(minutes=30)
        ).strftime("%Y-%m-%dT%H:%M")

        # Intentar registrar la cita.
        respuesta = self.client.post(
            reverse("agendar_cita", args=[self.servicio.id]),
            {
                "mascota": self.mascota.id,
                "fecha_hora": fecha,
                "observaciones": ""
            }
        )

        # Validar que la cita sea rechazada.
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(Cita.objects.count(), 0)

    def test_rechazar_horario_ocupado(self):
        # Calcular una fecha futura para ocupar el horario.
        fecha = timezone.make_aware(
            timezone.datetime.combine(
                timezone.localdate() + timedelta(days=2),
                timezone.datetime.strptime("10:00", "%H:%M").time()
            )
        )

        while timezone.localtime(fecha).weekday() == 6:
            fecha += timedelta(days=1)

        # Registrar una cita que ocupe el horario.
        Cita.objects.create(
            cliente=self.usuario,
            mascota=self.mascota,
            servicio=self.servicio,
            fecha_hora=fecha
        )

        # Intentar agendar otra cita en un horario que se cruza.
        respuesta = self.client.post(
            reverse("agendar_cita", args=[self.servicio.id]),
            {
                "mascota": self.mascota.id,
                "fecha_hora": timezone.localtime(
                    fecha + timedelta(minutes=30)
                ).strftime("%Y-%m-%dT%H:%M"),
                "observaciones": ""
            }
        )

        # Validar que no se permita ocupar el mismo horario.
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(Cita.objects.count(), 1)
        self.assertContains(respuesta, "Ese horario ya está ocupado.")

    def test_mostrar_solo_citas_del_cliente(self):
        # Registrar una cita para el usuario actual.
        Cita.objects.create(
            cliente=self.usuario,
            mascota=self.mascota,
            servicio=self.servicio,
            fecha_hora=timezone.make_aware(
                timezone.datetime.combine(
                    timezone.localdate() + timedelta(days=2),
                    timezone.datetime.strptime("10:00", "%H:%M").time()
                )
            )
        )

        # Registrar otra cita para un usuario diferente.
        Cita.objects.create(
            cliente=self.otro_usuario,
            mascota=self.otra_mascota,
            servicio=self.servicio,
            fecha_hora=timezone.make_aware(
                timezone.datetime.combine(
                    timezone.localdate() + timedelta(days=3),
                    timezone.datetime.strptime("10:00", "%H:%M").time()
                )
            )
        )

        # Consultar las citas del usuario actual.
        respuesta = self.client.get(reverse("mis_citas"))

        # Validar que solo se muestre su cita.
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.context["citas"].count(), 1)

    def test_cancelar_cita(self):
        # Registrar una cita para probar su cancelación.
        cita = Cita.objects.create(
            cliente=self.usuario,
            mascota=self.mascota,
            servicio=self.servicio,
            fecha_hora=timezone.make_aware(
                timezone.datetime.combine(
                    timezone.localdate() + timedelta(days=2),
                    timezone.datetime.strptime("10:00", "%H:%M").time()
                )
            )
        )

        # Enviar la solicitud para cancelar la cita.
        respuesta = self.client.post(
            reverse("cancelar_cita", args=[cita.id])
        )

        # Consultar y validar el nuevo estado.
        cita.refresh_from_db()
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(cita.estado, "CANCELADA")

    def test_no_cancelar_cita_de_otro_usuario(self):
        # Crear una cita perteneciente a otro usuario.
        cita = Cita.objects.create(
            cliente=self.otro_usuario,
            mascota=self.otra_mascota,
            servicio=self.servicio,
            fecha_hora=timezone.make_aware(
                timezone.datetime.combine(
                    timezone.localdate() + timedelta(days=2),
                    timezone.datetime.strptime("10:00", "%H:%M").time()
                )
            )
        )

        # Intentar cancelar una cita ajena.
        respuesta = self.client.post(
            reverse("cancelar_cita", args=[cita.id])
        )

        # Validar que el acceso sea rechazado.
        self.assertEqual(respuesta.status_code, 404)

    def test_agendar_cita_requiere_autenticacion(self):
        # Cerrar la sesión del usuario.
        self.client.logout()

        # Intentar acceder al formulario sin iniciar sesión.
        respuesta = self.client.get(
            reverse("agendar_cita", args=[self.servicio.id])
        )

        # Validar que se solicite iniciar sesión.
        self.assertEqual(respuesta.status_code, 302)
