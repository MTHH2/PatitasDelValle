
# Importar las herramientas para mostrar páginas y redireccionar.
from django.shortcuts import render, redirect

# Importar las funciones de autenticación de Django.
from django.contrib.auth import login, logout, authenticate

# Importar el decorador para proteger las vistas.
from django.contrib.auth.decorators import login_required

# Importar los grupos de usuarios.
from django.contrib.auth.models import Group

# Importar los mensajes que se muestran al usuario.
from django.contrib import messages

# Importar la validación de direcciones para evitar redirecciones externas.
from django.utils.http import url_has_allowed_host_and_scheme

# Importar las herramientas para preparar el contenido del correo.
from django.template.loader import render_to_string
from django.utils.html import strip_tags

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


# Preparar el registro de errores de esta aplicación.
logger = logging.getLogger(__name__)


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

            # Guardar el usuario y su perfil.
            usuario = formulario.save()

            # Buscar el grupo Cliente o crearlo si no existe.
            grupo_cliente, creado = Group.objects.get_or_create(
                name="Cliente"
            )

            # Asignar el usuario al grupo Cliente.
            usuario.groups.add(grupo_cliente)

            # Iniciar la sesión del usuario recién registrado.
            login(request, usuario)

            # Comprobar si el usuario tiene un correo registrado.
            if usuario.email:

                try:
                    # Preparar los datos para la plantilla del correo.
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
                    # Registrar el error sin interrumpir el registro.
                    logger.exception(
                        "No fue posible enviar el correo de bienvenida."
                    )

            # Preparar el mensaje de bienvenida.
            mensaje = (
                f"¡Bienvenido(a), {usuario.first_name} "
                f"{usuario.last_name}! Su cuenta fue creada correctamente."
            )

            # Mostrar el mensaje de bienvenida.
            messages.success(request, mensaje)

            # Redirigir a la página principal.
            return redirect("inicio")

    else:
        # Crear un formulario vacío para mostrarlo.
        formulario = RegistroForm()

    # Preparar los datos para la plantilla.
    contexto = {
        "formulario": formulario,
    }

    # Mostrar el formulario de registro.
    return render(request, "usuarios/registro.html", contexto)


# Mostrar el formulario para iniciar sesión.
def iniciar_sesion(request):

    # Obtener la dirección a la que el usuario intentaba ingresar.
    # Puede llegar desde la URL o desde el formulario enviado.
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
            "Usuario o contraseña incorrectos."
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
