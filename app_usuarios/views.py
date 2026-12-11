
# Importar las funciones para mostrar y redirigir páginas.
from django.shortcuts import render, redirect
# Importar las funciones de autenticación.
from django.contrib.auth import login, logout, authenticate
# Importar los mensajes de Django.
from django.contrib import messages
# Importar el formulario de registro.
from .forms import RegistroForm
# Importar el modelo de servicios del catálogo.
from app_catalogo.models import Servicio


# Definir la vista que muestra la página principal.
def inicio(request):
    # Consultar los servicios que están activos en la base de datos.
    servicios = Servicio.objects.filter(activo=True)

    # Preparar los datos que se envían a la plantilla.
    contexto = {
        'servicios': servicios,
    }

    # Mostrar la página principal con los servicios disponibles.
    return render(request, 'usuarios/inicio.html', contexto)


# Definir la vista para registrar usuarios.
def registro(request):
    # Comprobar si se enviaron datos desde el formulario.
    if request.method == 'POST':
        # Recibir y validar los datos enviados.
        formulario = RegistroForm(request.POST)

        # Comprobar si todos los datos son válidos.
        if formulario.is_valid():
            # Guardar el usuario y su perfil.
            usuario = formulario.save()
            # Iniciar la sesión del usuario recién registrado.
            login(request, usuario)
            # Preparar el mensaje con el nombre y los apellidos.
            mensaje = f'¡Bienvenido(a), {usuario.first_name} {usuario.last_name}! Su cuenta fue creada correctamente.'
            # Mostrar el mensaje de bienvenida.
            messages.success(request, mensaje)
            # Redirigir a la página principal.
            return redirect('inicio')
    else:
        # Crear un formulario vacío para mostrarlo.
        formulario = RegistroForm()

    # Preparar los datos para la plantilla.
    contexto = {
        'formulario': formulario,
    }

    # Mostrar el formulario de registro.
    return render(request, 'usuarios/registro.html', contexto)


# Definir la vista para iniciar sesión.
def iniciar_sesion(request):
    # Comprobar si se enviaron los datos del formulario.
    if request.method == 'POST':
        # Obtener el nombre de usuario.
        nombre_usuario = request.POST.get('username')
        # Obtener la contraseña.
        contrasena = request.POST.get('password')
        # Comprobar las credenciales del usuario.
        usuario = authenticate(request, username=nombre_usuario, password=contrasena)

        # Comprobar si las credenciales son correctas.
        if usuario is not None:
            # Iniciar la sesión del usuario.
            login(request, usuario)
            # Mostrar un mensaje de bienvenida.
            messages.success(request, 'Has iniciado sesión correctamente.')
            # Redirigir a la página principal.
            return redirect('inicio')

        # Mostrar el mensaje cuando los datos son incorrectos.
        messages.error(request, 'Usuario o contraseña incorrectos.')

    # Mostrar el formulario de inicio de sesión.
    return render(request, 'usuarios/login.html')


# Definir la vista para cerrar sesión.
def cerrar_sesion(request):
    # Comprobar que la solicitud sea de tipo POST.
    if request.method == 'POST':
        # Cerrar la sesión del usuario actual.
        logout(request)
        # Mostrar un mensaje de confirmación.
        messages.success(request, 'Has cerrado sesión correctamente.')

    # Redirigir a la página principal.
    return redirect('inicio')
