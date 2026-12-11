
from decimal import Decimal

from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from app_catalogo.models import Producto


def carrito(request):
    carrito_sesion = request.session.get("carrito", {})
    productos_carrito = []
    total = Decimal("0.00")

    for producto_id, cantidad in list(carrito_sesion.items()):
        producto = Producto.objects.filter(
            id=producto_id,
            disponible=True,
            stock__gt=0
        ).first()

        if not producto:
            carrito_sesion.pop(producto_id)
            continue

        cantidad = int(cantidad)
        subtotal = producto.precio * cantidad
        total += subtotal

        productos_carrito.append({
            "producto": producto,
            "cantidad": cantidad,
            "subtotal": subtotal,
        })

    request.session["carrito"] = carrito_sesion

    return render(request, "pedidos/carrito.html", {
        "productos_carrito": productos_carrito,
        "total": total,
    })


@require_POST
def agregar_carrito(request, producto_id):
    producto = get_object_or_404(
        Producto,
        id=producto_id,
        disponible=True
    )

    try:
        cantidad = int(request.POST.get("cantidad", 1))
    except (ValueError, TypeError):
        cantidad = 1

    if cantidad < 1:
        messages.error(request, "La cantidad debe ser mayor que cero.")
        return redirect("catalogo")

    carrito_sesion = request.session.get("carrito", {})
    cantidad_actual = int(carrito_sesion.get(str(producto.id), 0))

    if cantidad_actual + cantidad > producto.stock:
        messages.error(request, "No hay suficientes unidades disponibles.")
        return redirect("carrito")

    carrito_sesion[str(producto.id)] = cantidad_actual + cantidad
    request.session["carrito"] = carrito_sesion

    messages.success(request, "Producto agregado al carrito.")
    return redirect("carrito")


@require_POST
def actualizar_carrito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    carrito_sesion = request.session.get("carrito", {})

    try:
        cantidad = int(request.POST.get("cantidad", 1))
    except (ValueError, TypeError):
        cantidad = 1

    if cantidad < 1:
        carrito_sesion.pop(str(producto_id), None)
        messages.success(request, "Producto eliminado del carrito.")

    elif cantidad > producto.stock:
        messages.error(request, "No hay suficientes unidades disponibles.")

    else:
        carrito_sesion[str(producto_id)] = cantidad
        messages.success(request, "Cantidad actualizada.")

    request.session["carrito"] = carrito_sesion
    return redirect("carrito")


@require_POST
def eliminar_carrito(request, producto_id):
    carrito_sesion = request.session.get("carrito", {})
    carrito_sesion.pop(str(producto_id), None)

    request.session["carrito"] = carrito_sesion
    messages.success(request, "Producto eliminado del carrito.")

    return redirect("carrito")
