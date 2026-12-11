
# Importar la función para mostrar plantillas HTML.
from django.shortcuts import render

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
