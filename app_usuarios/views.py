
# Importar las herramientas para mostrar páginas y redireccionar.
from django.shortcuts import render, redirect
from django.urls import reverse
# Importar las funciones de autenticación de Django.
from django.contrib.auth import login, logout, authenticate, get_user_model

# Importar el generador de tokens para verificar correos.
from django.contrib.auth.tokens import default_token_generator

# Importar el decorador para proteger las vistas.
from django.contrib.auth.decorators import login_required

# Importar los grupos de usuarios.
from django.contrib.auth.models import Group

# Importar los mensajes que se muestran al usuario.
from django.contrib import messages

# Importar la validación de direcciones para evitar redirecciones externas.
from django.utils.http import (
    url_has_allowed_host_and_scheme,
    urlsafe_base64_encode,
    urlsafe_base64_decode
)

# Importar las herramientas para preparar el contenido del correo.
from django.template.loader import render_to_string
from django.utils.html import strip_tags

# Importar las herramientas para codificar identificadores.
from django.utils.encoding import force_bytes

# Importar las herramientas para registrar errores.
import logging

# Importar la función para enviar correos mediante Brevo.
from pr_patitas.brevo_api import enviar_correo

# Importar los formularios de registro y mascotas.
from .forms import RegistroForm, MascotaForm

# Importar los modelos de perfil y mascota.
from .models import Perfil, Mascota

# Importar los modelos de servicios y productos.
from app_catalogo.models import Servicio, Producto


# Obtener el modelo de usuario del proyecto.
Usuario = get_user_model()

# Preparar el registro de errores de esta aplicación.
logger = logging.getLogger(__name__)


# Enviar el enlace para verificar el correo electrónico.
def enviar_correo_verificacion(usuario, request):

    # Codificar el identificador del usuario.
    uid = urlsafe_base64_encode(force_bytes(usuario.pk))

    # Generar un token único para la verificación.
    token = default_token_generator.make_token(usuario)

    # Construir la dirección completa de verificación.
    enlace = request.build_absolute_uri(
        reverse("verificar_correo", kwargs={
            "uidb64": uid,
            "token": token
        })
    )

    # Preparar los datos para la plantilla.
    contexto = {
        "usuario": usuario.first_name or usuario.username,
        "enlace_verificacion": enlace,
    }

    # Generar el contenido HTML del correo.
    contenido_html = render_to_string(
        "usuarios/correos/verificacion_correo.html",
        contexto
    )

    # Generar una versión de texto del correo.
    contenido_texto = strip_tags(contenido_html)

    # Enviar el correo mediante Brevo.
    enviar_correo(
        destinatario=usuario.email,
        asunto="Verifica tu correo | Patitas del Valle",
        contenido_html=contenido_html,
        nombre_destinatario=usuario.first_name or usuario.username,
        contenido_texto=contenido_texto
    )


# Mostrar la página principal del proyecto.
def inicio(request):

    # Consultar los servicios que están activos.
    servicios = Servicio.objects.filter(activo=True)

    # Consultar los productos disponibles y con existencias.
    productos = Producto.objects.filter(
        disponible=True,
        stock__gt=0
    ).select_related("categoria")[:6]

    # Preparar los datos que se enviarán a la plantilla.
    contexto = {
        "servicios": servicios,
        "productos": productos,
    }

    # Mostrar la página principal.
    return render(request, "usuarios/inicio.html", contexto)


# Mostrar el formulario para registrar usuarios.
def registro(request):

    # Comprobar si se enviaron datos desde el formulario.
    if request.method == "POST":

        # Recibir y validar los datos enviados.
        formulario = RegistroForm(request.POST)

        # Comprobar si todos los datos son válidos.
        if formulario.is_valid():

            # Guardar el usuario y su perfil como cuenta inactiva.
            usuario = formulario.save()

            # Buscar el grupo Cliente o crearlo si no existe.
            grupo_cliente, creado = Group.objects.get_or_create(
                name="Cliente"
            )

            # Asignar el usuario al grupo Cliente.
            usuario.groups.add(grupo_cliente)

            try:
                # Enviar el enlace para verificar el correo.
                enviar_correo_verificacion(usuario, request)

                # Informar que debe revisar su correo.
                messages.success(
                    request,
                    "Tu cuenta fue creada. Revisa tu correo para verificarla."
                )

            except Exception:
                # Registrar el error sin activar la cuenta.
                logger.exception(
                    "No fue posible enviar el correo de verificación."
                )

                # Informar que debe solicitar nuevamente el enlace.
                messages.error(
                    request,
                    "La cuenta fue creada, pero no se pudo enviar el correo. "
                    "Puedes solicitar otro enlace desde la opción de reenvío."
                )

            # Mostrar la página para verificar o reenviar el correo.
            return render(
                request,
                "usuarios/verificacion_pendiente.html",
                {"email": usuario.email}
            )

    else:
        # Crear un formulario vacío para mostrarlo.
        formulario = RegistroForm()

    # Preparar los datos para la plantilla.
    contexto = {
        "formulario": formulario,
    }

    # Mostrar el formulario de registro.
    return render(request, "usuarios/registro.html", contexto)


# Verificar el correo y activar la cuenta.
def verificar_correo(request, uidb64, token):

    try:
        # Decodificar el identificador del usuario.
        uid = urlsafe_base64_decode(uidb64).decode()

        # Buscar el usuario correspondiente.
        usuario = Usuario.objects.get(pk=uid)

    except (
        TypeError,
        ValueError,
        OverflowError,
        UnicodeDecodeError,
        Usuario.DoesNotExist
    ):
        # Mostrar un resultado cuando el enlace no sea válido.
        return render(
            request,
            "usuarios/verificacion_resultado.html",
            {"verificado": False}
        )

    # Comprobar si la cuenta ya fue activada.
    if usuario.is_active:
        return render(
            request,
            "usuarios/verificacion_resultado.html",
            {"verificado": True, "ya_verificado": True}
        )

    # Comprobar que el token sea válido y no haya caducado.
    if not default_token_generator.check_token(usuario, token):
        return render(
            request,
            "usuarios/verificacion_resultado.html",
            {"verificado": False}
        )

    # Activar la cuenta después de verificar el enlace.
    usuario.is_active = True
    usuario.save(update_fields=["is_active"])

    try:
        # Preparar los datos para el correo de bienvenida.
        contexto_correo = {
            "usuario": usuario.first_name or usuario.username,
        }

        # Generar el contenido HTML del correo.
        contenido_html = render_to_string(
            "usuarios/correos/bienvenida.html",
            contexto_correo
        )

        # Generar una versión de texto del correo.
        contenido_texto = strip_tags(contenido_html)

        # Enviar el correo de bienvenida.
        enviar_correo(
            destinatario=usuario.email,
            asunto="Bienvenido a Patitas del Valle",
            contenido_html=contenido_html,
            nombre_destinatario=usuario.first_name or usuario.username,
            contenido_texto=contenido_texto
        )

    except Exception:
        # Registrar el error sin desactivar la cuenta.
        logger.exception(
            "No fue posible enviar el correo de bienvenida."
        )

    # Mostrar el resultado de la verificación.
    return render(
        request,
        "usuarios/verificacion_resultado.html",
        {"verificado": True, "ya_verificado": False}
    )


# Permitir solicitar nuevamente el correo de verificación.
def reenviar_verificacion(request):

    # Comprobar si se enviaron datos desde el formulario.
    if request.method == "POST":

        # Obtener el correo ingresado.
        email = request.POST.get("email", "").strip()

        # Buscar una cuenta inactiva con ese correo.
        usuario = Usuario.objects.filter(
            email__iexact=email,
            is_active=False
        ).first()

        if usuario:
            try:
                # Enviar un nuevo enlace de verificación.
                enviar_correo_verificacion(usuario, request)

            except Exception:
                # Registrar el error sin revelar información de la cuenta.
                logger.exception(
                    "No fue posible reenviar el correo de verificación."
                )

        # Mostrar siempre el mismo mensaje para proteger la información.
        messages.info(
            request,
            "Si existe una cuenta pendiente con ese correo, "
            "recibirás un nuevo enlace de verificación."
        )

        # Regresar al inicio de sesión.
        return redirect("login")

    # Mostrar el formulario para solicitar otro enlace.
    return render(
        request,
        "usuarios/verificacion_pendiente.html"
    )


# Mostrar el formulario para iniciar sesión.
def iniciar_sesion(request):

    # Obtener la dirección a la que el usuario intentaba ingresar.
    siguiente = (
        request.POST.get("next")
        or request.GET.get("next", "")
    )

    # Comprobar si se enviaron los datos del formulario.
    if request.method == "POST":

        # Obtener el nombre de usuario.
        nombre_usuario = request.POST.get("username")

        # Obtener la contraseña.
        contrasena = request.POST.get("password")

        # Comprobar las credenciales del usuario.
        usuario = authenticate(
            request,
            username=nombre_usuario,
            password=contrasena
        )

        # Comprobar si las credenciales son correctas.
        if usuario is not None:

            # Iniciar la sesión del usuario.
            login(request, usuario)

            # Mostrar un mensaje de bienvenida.
            messages.success(
                request,
                "Has iniciado sesión correctamente."
            )

            # Validar que la dirección de regreso pertenezca al mismo sitio.
            if siguiente and url_has_allowed_host_and_scheme(
                siguiente,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure()
            ):
                # Continuar hacia la página que el usuario solicitó.
                return redirect(siguiente)

            # Utilizar Inicio cuando no exista una dirección válida.
            return redirect("inicio")

        # Mostrar el mensaje cuando los datos sean incorrectos.
        messages.error(
            request,
            "Usuario o contraseña incorrectos. "
            "Si acabas de registrarte, verifica tu correo antes de ingresar."
        )

    # Mostrar el formulario y conservar la dirección de regreso.
    return render(request, "usuarios/login.html", {
        "next": siguiente
    })


# Definir la vista para cerrar sesión.
def cerrar_sesion(request):

    # Comprobar que la solicitud sea de tipo POST.
    if request.method == "POST":

        # Cerrar la sesión del usuario actual.
        logout(request)

        # Mostrar un mensaje de confirmación.
        messages.success(
            request,
            "Has cerrado sesión correctamente."
        )

    # Redirigir a la página principal.
    return redirect("inicio")


# Proteger la vista del perfil para usuarios autenticados.
@login_required
def perfil(request):

    # Consultar el perfil del usuario actual.
    datos_perfil = Perfil.objects.get(usuario=request.user)

    # Consultar únicamente las mascotas del usuario actual.
    mascotas = Mascota.objects.filter(
        propietario=request.user
    )

    # Preparar los datos para la plantilla.
    contexto = {
        "perfil": datos_perfil,
        "mascotas": mascotas,
    }

    # Mostrar la información del perfil.
    return render(request, "usuarios/perfil.html", contexto)


# Proteger la vista para registrar mascotas.
@login_required
def nueva_mascota(request):

    # Comprobar si se enviaron datos desde el formulario.
    if request.method == "POST":

        # Recibir los datos del formulario.
        formulario = MascotaForm(request.POST)

        # Comprobar si los datos son válidos.
        if formulario.is_valid():

            # Preparar la mascota sin guardarla todavía.
            mascota = formulario.save(commit=False)

            # Asignar como propietario al usuario actual.
            mascota.propietario = request.user

            # Guardar la mascota.
            mascota.save()

            # Mostrar un mensaje de confirmación.
            messages.success(
                request,
                "La mascota fue registrada correctamente."
            )

            # Redirigir al perfil.
            return redirect("perfil")

    else:
        # Crear un formulario vacío.
        formulario = MascotaForm()

    # Preparar los datos para la plantilla.
    contexto = {
        "formulario": formulario,
    }

    # Mostrar el formulario de mascotas.
    return render(request, "usuarios/nueva_mascota.html", contexto)
