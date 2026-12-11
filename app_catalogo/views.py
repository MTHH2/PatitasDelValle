
# Importar las herramientas para mostrar páginas y buscar registros.
from django.shortcuts import render, get_object_or_404

# Importar los modelos del catálogo.
from .models import Categoria, Producto, Servicio


# Mostrar los productos disponibles.
def lista_productos(request):
    # Consultar los productos disponibles.
    productos = Producto.objects.filter(disponible=True, stock__gt=0).select_related("categoria")

    # Consultar todas las categorías.
    categorias = Categoria.objects.all()

    # Obtener el texto de búsqueda.
    busqueda = request.GET.get("buscar", "").strip()

    # Obtener la categoría seleccionada.
    categoria_id = request.GET.get("categoria", "")

    # Filtrar los productos por nombre o descripción.
    if busqueda:
        productos = productos.filter(nombre__icontains=busqueda) | productos.filter(descripcion__icontains=busqueda)

    # Filtrar los productos por categoría.
    if categoria_id:
        productos = productos.filter(categoria_id=categoria_id)

    # Preparar los datos de la página.
    contexto = {
        "productos": productos,
        "categorias": categorias,
        "busqueda": busqueda,
        "categoria_seleccionada": categoria_id,
    }

    # Mostrar el catálogo.
    return render(request, "catalogo/lista_productos.html", contexto)


# Mostrar el detalle de un producto.
def detalle_producto(request, producto_id):
    # Buscar el producto o mostrar un error 404.
    producto = get_object_or_404(Producto, id=producto_id, disponible=True)

    # Mostrar la información del producto.
    return render(request, "catalogo/detalle_producto.html", {"producto": producto})


# Mostrar los servicios activos.
def lista_servicios(request):
    # Consultar los servicios activos.
    servicios = Servicio.objects.filter(activo=True)

    # Mostrar los servicios disponibles.
    return render(request, "catalogo/lista_servicios.html", {"servicios": servicios})
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import redirect, render

from .servicios.datos_ejemplo import cargar_datos_ejemplo


@staff_member_required
def cargar_ejemplos(request):
    if request.method == "POST":
        resultado = cargar_datos_ejemplo()

        messages.success(
            request,
            f"Datos cargados. Categorías: {resultado['categorias']}, "
            f"productos nuevos: {resultado['productos']}, "
            f"servicios nuevos: {resultado['servicios']}."
        )

        return redirect("admin:index")

    return render(request, "admin/cargar_ejemplos.html")
