
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from app_catalogo.models import Producto
from .forms import ConfirmarPedidoForm
from .models import Pedido, DetallePedido


# Mostrar los productos agregados al carrito.
def carrito(request):
    carrito_sesion = request.session.get("carrito", {})
    productos_carrito = []
    total = Decimal("0.00")

    # Recorrer los productos guardados en la sesión.
    for producto_id, cantidad in list(carrito_sesion.items()):
        producto = Producto.objects.filter(
            id=producto_id,
            disponible=True,
            stock__gt=0
        ).first()

        # Eliminar los productos que ya no estén disponibles.
        if not producto:
            carrito_sesion.pop(producto_id)
            continue

        # Calcular el subtotal de cada producto.
        cantidad = int(cantidad)
        subtotal = producto.precio * cantidad
        total += subtotal

        # Guardar la información del producto en el resumen.
        productos_carrito.append({
            "producto": producto,
            "cantidad": cantidad,
            "subtotal": subtotal,
        })

    # Actualizar el carrito de la sesión.
    request.session["carrito"] = carrito_sesion

    # Mostrar el contenido del carrito.
    return render(request, "pedidos/carrito.html", {
        "productos_carrito": productos_carrito,
        "total": total,
    })


# Agregar un producto al carrito.
@require_POST
def agregar_carrito(request, producto_id):
    producto = get_object_or_404(
        Producto,
        id=producto_id,
        disponible=True
    )

    # Validar la cantidad recibida.
    try:
        cantidad = int(request.POST.get("cantidad", 1))
    except (ValueError, TypeError):
        cantidad = 1

    if cantidad < 1:
        messages.error(request, "La cantidad debe ser mayor que cero.")
        return redirect("catalogo")

    # Consultar los productos guardados en la sesión.
    carrito_sesion = request.session.get("carrito", {})
    cantidad_actual = int(carrito_sesion.get(str(producto.id), 0))

    # Validar que exista suficiente inventario.
    if cantidad_actual + cantidad > producto.stock:
        messages.error(request, "No hay suficientes unidades disponibles.")
        return redirect("carrito")

    # Guardar la cantidad actualizada en el carrito.
    carrito_sesion[str(producto.id)] = cantidad_actual + cantidad
    request.session["carrito"] = carrito_sesion

    messages.success(request, "Producto agregado al carrito.")
    return redirect("carrito")


# Actualizar la cantidad de un producto del carrito.
@require_POST
def actualizar_carrito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    carrito_sesion = request.session.get("carrito", {})

    # Validar la cantidad recibida.
    try:
        cantidad = int(request.POST.get("cantidad", 1))
    except (ValueError, TypeError):
        cantidad = 1

    # Eliminar el producto si la cantidad no es válida.
    if cantidad < 1:
        carrito_sesion.pop(str(producto_id), None)
        messages.success(request, "Producto eliminado del carrito.")

    # Validar que la cantidad no supere el inventario.
    elif cantidad > producto.stock:
        messages.error(request, "No hay suficientes unidades disponibles.")

    else:
        # Guardar la nueva cantidad del producto.
        carrito_sesion[str(producto_id)] = cantidad
        messages.success(request, "Cantidad actualizada.")

    request.session["carrito"] = carrito_sesion
    return redirect("carrito")


# Eliminar un producto del carrito.
@require_POST
def eliminar_carrito(request, producto_id):
    carrito_sesion = request.session.get("carrito", {})

    # Eliminar el producto de la sesión.
    carrito_sesion.pop(str(producto_id), None)
    request.session["carrito"] = carrito_sesion

    messages.success(request, "Producto eliminado del carrito.")
    return redirect("carrito")


# Confirmar la compra y registrar el pedido.
@login_required
def confirmar_pedido(request):
    carrito_sesion = request.session.get("carrito", {})

    # Validar que existan productos en el carrito.
    if not carrito_sesion:
        messages.error(request, "Tu carrito está vacío.")
        return redirect("carrito")

    # Validar las cantidades guardadas en la sesión.
    try:
        cantidades = {
            str(producto_id): int(cantidad)
            for producto_id, cantidad in carrito_sesion.items()
        }
    except (ValueError, TypeError):
        messages.error(request, "El carrito contiene cantidades inválidas.")
        return redirect("carrito")

    if any(cantidad < 1 for cantidad in cantidades.values()):
        messages.error(request, "Las cantidades del carrito no son válidas.")
        return redirect("carrito")

    # Consultar los productos disponibles.
    productos = Producto.objects.filter(
        id__in=cantidades,
        disponible=True
    ).select_related("categoria")

    productos_por_id = {
        str(producto.id): producto
        for producto in productos
    }

    # Validar que todos los productos sigan disponibles.
    if len(productos_por_id) != len(cantidades):
        messages.error(request, "Uno o más productos ya no están disponibles.")
        return redirect("carrito")

    # Calcular el total de la compra.
    productos_carrito = []
    total = Decimal("0.00")

    for producto_id, cantidad in cantidades.items():
        producto = productos_por_id[producto_id]
        subtotal = producto.precio * cantidad
        total += subtotal

        # Guardar los productos en el resumen.
        productos_carrito.append({
            "producto": producto,
            "cantidad": cantidad,
            "subtotal": subtotal,
        })

    # Consultar la dirección guardada en el perfil.
    perfil = getattr(request.user, "perfil", None)
    direccion = ""

    if perfil:
        direccion = perfil.direccion

        if perfil.barrio:
            direccion = f"{direccion}, {perfil.barrio}" if direccion else perfil.barrio

    # Preparar el formulario de confirmación.
    form = ConfirmarPedidoForm(
        request.POST or None,
        initial={"direccion_entrega": direccion}
    )

    # Procesar la compra cuando se envíe el formulario.
    if request.method == "POST" and form.is_valid():

        # Iniciar una transacción para proteger el inventario.
        with transaction.atomic():

            # Bloquear los productos mientras se valida la compra.
            productos_bloqueados = Producto.objects.select_for_update().filter(
                id__in=cantidades,
                disponible=True
            )

            productos_por_id = {
                str(producto.id): producto
                for producto in productos_bloqueados
            }

            # Validar que todos los productos continúen disponibles.
            if len(productos_por_id) != len(cantidades):
                messages.error(request, "Uno o más productos ya no están disponibles.")
                return redirect("carrito")

            # Validar el inventario antes de registrar el pedido.
            for producto_id, cantidad in cantidades.items():
                producto = productos_por_id[producto_id]

                if producto.stock < cantidad:
                    messages.error(
                        request,
                        f"No hay suficientes unidades de {producto.nombre}."
                    )
                    return redirect("carrito")

            # Guardar el pedido con los datos del formulario.
            pedido = form.save(commit=False)
            pedido.cliente = request.user
            pedido.total = total
            pedido.save()

            # Registrar los detalles y descontar el inventario.
            for producto_id, cantidad in cantidades.items():
                producto = productos_por_id[producto_id]

                DetallePedido.objects.create(
                    pedido=pedido,
                    producto=producto,
                    nombre_producto=producto.nombre,
                    precio_unitario=producto.precio,
                    cantidad=cantidad
                )

                # Descontar las unidades compradas del inventario.
                producto.stock -= cantidad
                producto.save(update_fields=["stock"])

        # Vaciar el carrito después de completar la compra.
        request.session["carrito"] = {}

        messages.success(
            request,
            f"Tu pedido #{pedido.id} fue registrado correctamente."
        )

        # Mostrar el comprobante del pedido registrado.
        return redirect("detalle_pedido", pedido_id=pedido.id)

    # Mostrar el formulario y el resumen de la compra.
    return render(request, "pedidos/confirmar_pedido.html", {
        "form": form,
        "productos_carrito": productos_carrito,
        "total": total,
    })


# Mostrar los pedidos del cliente autenticado.
@login_required
def mis_pedidos(request):
    pedidos = Pedido.objects.filter(
        cliente=request.user
    )

    # Mostrar el historial de compras.
    return render(request, "pedidos/mis_pedidos.html", {
        "pedidos": pedidos,
    })


# Consultar los detalles de un pedido.
@login_required
def detalle_pedido(request, pedido_id):
    pedido = get_object_or_404(
        Pedido.objects.prefetch_related("detalles"),
        id=pedido_id,
        cliente=request.user
    )

    # Mostrar la información del pedido.
    return render(request, "pedidos/detalle_pedido.html", {
        "pedido": pedido,
    })
