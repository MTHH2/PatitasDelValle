
# Importar Decimal para realizar cálculos monetarios sin perder precisión.
from decimal import Decimal

# Importar los mensajes que se muestran al usuario.
from django.contrib import messages

# Importar el decorador para exigir que el usuario tenga una sesión iniciada.
from django.contrib.auth.decorators import login_required

# Importar las transacciones para proteger el registro de pedidos.
from django.db import transaction

# Importar las herramientas para mostrar páginas y redireccionar.
from django.shortcuts import render, redirect, get_object_or_404

# Importar el decorador para aceptar únicamente solicitudes POST.
from django.views.decorators.http import require_POST

# Importar el modelo de productos.
from app_catalogo.models import Producto

# Importar el formulario para confirmar los pedidos.
from .forms import ConfirmarPedidoForm

# Importar los modelos de pedidos y sus detalles.
from .models import Pedido, DetallePedido


# Validar y convertir las cantidades recibidas.
def convertir_cantidad(valor, permitir_cero=False):
    # Intentar convertir el valor recibido a un número entero.
    try:
        cantidad = int(valor)
    except (ValueError, TypeError):
        # Retornar None cuando el dato no sea un número entero válido.
        return None

    # Definir el valor mínimo permitido.
    minimo = 0 if permitir_cero else 1

    # Impedir cantidades inferiores al mínimo establecido.
    if cantidad < minimo:
        return None

    # Retornar la cantidad cuando cumple la validación.
    return cantidad


# Mostrar los productos agregados al carrito.
def carrito(request):
    # Obtener los productos almacenados en la sesión.
    carrito_sesion = request.session.get("carrito", {})

    # Comprobar que la información del carrito tenga el formato esperado.
    if not isinstance(carrito_sesion, dict):
        carrito_sesion = {}

    # Preparar las variables para mostrar los productos y el total.
    productos_carrito = []
    total = Decimal("0.00")

    # Recorrer los productos guardados en la sesión.
    for producto_id, cantidad_guardada in list(carrito_sesion.items()):
        # Buscar el producto solamente si está disponible y tiene inventario.
        producto = Producto.objects.filter(
            id=producto_id,
            disponible=True,
            stock__gt=0
        ).first()

        # Eliminar los productos que ya no estén disponibles.
        if not producto:
            carrito_sesion.pop(producto_id, None)
            continue

        # Validar la cantidad almacenada en la sesión.
        cantidad = convertir_cantidad(cantidad_guardada)

        # Eliminar cantidades inválidas para evitar cálculos incorrectos.
        if cantidad is None:
            carrito_sesion.pop(producto_id, None)
            messages.warning(
                request,
                "Se eliminó un producto del carrito porque tenía una cantidad inválida."
            )
            continue

        # Ajustar la cantidad si supera el inventario disponible.
        if cantidad > producto.stock:
            cantidad = producto.stock
            carrito_sesion[producto_id] = cantidad
            messages.warning(
                request,
                f"La cantidad de {producto.nombre} se ajustó al inventario disponible."
            )

        # Calcular el subtotal del producto.
        subtotal = producto.precio * cantidad
        total += subtotal

        # Guardar la información del producto para mostrarla en la página.
        productos_carrito.append({
            "producto": producto,
            "cantidad": cantidad,
            "subtotal": subtotal,
        })

    # Actualizar el carrito de la sesión con las cantidades válidas.
    request.session["carrito"] = carrito_sesion

    # Mostrar el contenido del carrito y el total calculado.
    return render(request, "pedidos/carrito.html", {
        "productos_carrito": productos_carrito,
        "total": total,
    })


# Agregar un producto al carrito.
@require_POST
def agregar_carrito(request, producto_id):
    # Buscar el producto y comprobar que esté disponible.
    producto = get_object_or_404(
        Producto,
        id=producto_id,
        disponible=True
    )

    # Obtener la cantidad enviada desde el formulario.
    cantidad_recibida = request.POST.get("cantidad", 1)

    # Validar que la cantidad sea un entero mayor que cero.
    cantidad = convertir_cantidad(cantidad_recibida)

    if cantidad is None:
        messages.error(
            request,
            "La cantidad debe ser un número entero mayor que cero."
        )
        return redirect("catalogo")

    # Obtener los productos guardados en la sesión.
    carrito_sesion = request.session.get("carrito", {})

    # Comprobar que el carrito tenga el formato esperado.
    if not isinstance(carrito_sesion, dict):
        carrito_sesion = {}

    # Obtener la cantidad que ya existe para ese producto.
    cantidad_actual = convertir_cantidad(
        carrito_sesion.get(str(producto.id), 0),
        permitir_cero=True
    )

    # Tratar una cantidad anterior inválida como cero.
    if cantidad_actual is None:
        cantidad_actual = 0

    # Comprobar que la nueva cantidad no supere el inventario.
    if cantidad_actual + cantidad > producto.stock:
        messages.error(
            request,
            "No hay suficientes unidades disponibles."
        )
        return redirect("carrito")

    # Guardar la cantidad actualizada en el carrito.
    carrito_sesion[str(producto.id)] = cantidad_actual + cantidad
    request.session["carrito"] = carrito_sesion

    # Informar que el producto fue agregado correctamente.
    messages.success(request, "Producto agregado al carrito.")

    return redirect("carrito")


# Actualizar la cantidad de un producto del carrito.
@require_POST
def actualizar_carrito(request, producto_id):
    # Buscar el producto que se quiere actualizar.
    producto = get_object_or_404(Producto, id=producto_id)

    # Obtener el carrito almacenado en la sesión.
    carrito_sesion = request.session.get("carrito", {})

    # Comprobar que el carrito tenga el formato esperado.
    if not isinstance(carrito_sesion, dict):
        carrito_sesion = {}

    # Obtener la cantidad enviada desde el formulario.
    cantidad_recibida = request.POST.get("cantidad", 1)

    # Validar que la cantidad sea un entero mayor que cero.
    cantidad = convertir_cantidad(cantidad_recibida)

    if cantidad is None:
        messages.error(
            request,
            "La cantidad debe ser un número entero mayor que cero."
        )
        return redirect("carrito")

    # Impedir que se soliciten más unidades que las disponibles.
    if cantidad > producto.stock:
        messages.error(
            request,
            "No hay suficientes unidades disponibles."
        )

    else:
        # Guardar la nueva cantidad del producto.
        carrito_sesion[str(producto_id)] = cantidad
        messages.success(request, "Cantidad actualizada.")

    # Actualizar la información del carrito.
    request.session["carrito"] = carrito_sesion

    return redirect("carrito")


# Eliminar un producto del carrito.
@require_POST
def eliminar_carrito(request, producto_id):
    # Obtener los productos guardados en la sesión.
    carrito_sesion = request.session.get("carrito", {})

    # Comprobar que el carrito tenga el formato esperado.
    if not isinstance(carrito_sesion, dict):
        carrito_sesion = {}

    # Eliminar el producto de la sesión.
    carrito_sesion.pop(str(producto_id), None)

    # Guardar el carrito actualizado.
    request.session["carrito"] = carrito_sesion

    # Informar que el producto fue eliminado.
    messages.success(request, "Producto eliminado del carrito.")

    return redirect("carrito")


# Confirmar la compra y registrar el pedido.
@login_required
def confirmar_pedido(request):
    # Obtener los productos almacenados en la sesión.
    carrito_sesion = request.session.get("carrito", {})

    # Validar que el carrito tenga el formato esperado.
    if not isinstance(carrito_sesion, dict):
        carrito_sesion = {}

    # Comprobar que existan productos en el carrito.
    if not carrito_sesion:
        messages.error(request, "Tu carrito está vacío.")
        return redirect("carrito")

    # Preparar un diccionario para almacenar las cantidades validadas.
    cantidades = {}

    # Validar individualmente todas las cantidades de la sesión.
    for producto_id, cantidad_guardada in carrito_sesion.items():
        cantidad = convertir_cantidad(cantidad_guardada)

        # Detener la compra si alguna cantidad es inválida.
        if cantidad is None:
            messages.error(
                request,
                "El carrito contiene cantidades inválidas."
            )
            return redirect("carrito")

        # Guardar únicamente las cantidades válidas.
        cantidades[str(producto_id)] = cantidad

    # Consultar los productos que siguen disponibles.
    productos = Producto.objects.filter(
        id__in=cantidades,
        disponible=True
    ).select_related("categoria")

    # Organizar los productos para consultarlos por su identificador.
    productos_por_id = {
        str(producto.id): producto
        for producto in productos
    }

    # Validar que todos los productos del carrito sigan disponibles.
    if len(productos_por_id) != len(cantidades):
        messages.error(
            request,
            "Uno o más productos ya no están disponibles."
        )
        return redirect("carrito")

    # Preparar el resumen de la compra y calcular el total.
    productos_carrito = []
    total = Decimal("0.00")

    # Recorrer los productos y calcular sus subtotales.
    for producto_id, cantidad in cantidades.items():
        producto = productos_por_id[producto_id]

        # Calcular el subtotal usando el precio del modelo.
        subtotal = producto.precio * cantidad
        total += subtotal

        # Guardar la información para mostrar el resumen de compra.
        productos_carrito.append({
            "producto": producto,
            "cantidad": cantidad,
            "subtotal": subtotal,
        })

    # Consultar la dirección guardada en el perfil del usuario.
    perfil = getattr(request.user, "perfil", None)
    direccion = ""

    if perfil:
        direccion = perfil.direccion

        # Agregar el barrio a la dirección cuando esté registrado.
        if perfil.barrio:
            direccion = (
                f"{direccion}, {perfil.barrio}"
                if direccion else perfil.barrio
            )

    # Preparar el formulario de confirmación del pedido.
    form = ConfirmarPedidoForm(
        request.POST or None,
        initial={"direccion_entrega": direccion}
    )

    # Procesar la compra cuando se envíe un formulario válido.
    if request.method == "POST" and form.is_valid():

        # Iniciar una transacción para proteger el registro y el inventario.
        with transaction.atomic():

            # Bloquear los productos mientras se valida la compra.
            productos_bloqueados = Producto.objects.select_for_update().filter(
                id__in=cantidades,
                disponible=True
            )

            # Organizar los productos bloqueados por identificador.
            productos_por_id = {
                str(producto.id): producto
                for producto in productos_bloqueados
            }

            # Comprobar que todos los productos continúen disponibles.
            if len(productos_por_id) != len(cantidades):
                messages.error(
                    request,
                    "Uno o más productos ya no están disponibles."
                )
                return redirect("carrito")

            # Validar el inventario antes de registrar el pedido.
            for producto_id, cantidad in cantidades.items():
                producto = productos_por_id[producto_id]

                # Impedir que se compre más de lo que existe en inventario.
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

                # Crear el detalle con el precio y la cantidad validados.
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

        # Informar que el pedido fue registrado.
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
    # Consultar únicamente los pedidos del usuario actual.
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
    # Buscar el pedido y sus detalles.
    # Comprobar también que pertenezca al usuario autenticado.
    pedido = get_object_or_404(
        Pedido.objects.prefetch_related("detalles"),
        id=pedido_id,
        cliente=request.user
    )

    # Mostrar la información del pedido.
    return render(request, "pedidos/detalle_pedido.html", {
        "pedido": pedido,
    })
