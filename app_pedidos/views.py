# Importar Decimal para realizar cálculos monetarios precisos.
from decimal import Decimal

# Importar las herramientas para registrar errores.
import logging

# Importar los mensajes que se muestran al usuario.
from django.contrib import messages

# Importar el decorador para exigir una sesión iniciada.
from django.contrib.auth.decorators import login_required

# Importar las transacciones para proteger el registro de pedidos.
from django.db import transaction

# Importar las herramientas para mostrar páginas y redireccionar.
from django.shortcuts import render, redirect, get_object_or_404

# Importar las herramientas para trabajar con fechas y horas.
from django.utils import timezone

# Importar las herramientas para preparar el contenido de los correos.
from django.template.loader import render_to_string
from django.utils.html import strip_tags

# Importar el decorador para aceptar únicamente solicitudes POST.
from django.views.decorators.http import require_POST

# Importar el modelo de productos.
from app_catalogo.models import Producto

# Importar el modelo de citas.
from app_agenda.models import Cita

# Importar el formulario para confirmar los pedidos.
from .forms import ConfirmarPedidoForm

# Importar los modelos de pedidos y sus detalles.
from .models import Pedido, DetallePedido, DetalleServicioPedido

# Importar la función para enviar correos mediante Brevo.
from pr_patitas.brevo_api import enviar_correo


# Configurar el registro de errores de esta aplicación.
logger = logging.getLogger(__name__)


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


# Consultar las reservas disponibles para incluir en un pedido.
def obtener_citas_disponibles(usuario):

    # Obtener los identificadores de las citas que ya pertenecen a un pedido.
    citas_registradas = DetalleServicioPedido.objects.values_list(
        "cita_id",
        flat=True
    )

    # Buscar las próximas citas que todavía no están incluidas en un pedido.
    citas = Cita.objects.filter(
        cliente=usuario,
        estado__in=["SOLICITADA", "CONFIRMADA"],
        fecha_hora__gte=timezone.now()
    ).exclude(
        id__in=citas_registradas
    ).select_related(
        "mascota",
        "servicio"
    ).order_by(
        "fecha_hora"
    )

    # Retornar las citas que pueden agregarse al pedido.
    return citas


# Enviar el correo con la confirmación del pedido.
def enviar_confirmacion_pedido(pedido):

    # Consultar el correo del cliente.
    destinatario = pedido.cliente.email

    # No enviar el correo si el cliente no tiene email registrado.
    if not destinatario:
        return

    try:
        # Consultar la fecha de creación en la zona horaria local.
        fecha = timezone.localtime(pedido.creado_en)

        # Obtener los detalles de productos y servicios.
        productos = pedido.detalles.all()
        servicios = pedido.detalles_servicios.all()

        # Preparar los datos que se mostrarán en el correo.
        contexto = {
            "cliente": (
                pedido.cliente.first_name or pedido.cliente.username
            ),
            "pedido": pedido,
            "productos": productos,
            "servicios": servicios,
            "fecha": fecha.strftime("%d/%m/%Y %I:%M %p"),
            "estado": pedido.get_estado_display(),
            "metodo_pago": pedido.get_metodo_pago_display(),
        }

        # Generar el contenido HTML de la plantilla.
        contenido_html = render_to_string(
            "pedidos/correos/confirmacion_pedido.html",
            contexto
        )

        # Generar una versión de texto sin etiquetas HTML.
        contenido_texto = strip_tags(contenido_html)

        # Enviar el correo de confirmación mediante Brevo.
        enviar_correo(
            destinatario=destinatario,
            asunto=f"Confirmación de tu pedido #{pedido.id} - Patitas del Valle",
            contenido_html=contenido_html,
            nombre_destinatario=pedido.cliente.first_name or pedido.cliente.username,
            contenido_texto=contenido_texto
        )

    except Exception:
        # Registrar el error sin afectar el pedido confirmado.
        logger.exception(
            "No fue posible enviar la confirmación del pedido #%s.",
            pedido.id
        )


# Mostrar los productos y servicios reservados en el carrito.
def carrito(request):

    # Obtener los productos almacenados en la sesión.
    carrito_sesion = request.session.get("carrito", {})

    # Comprobar que la información del carrito tenga el formato esperado.
    if not isinstance(carrito_sesion, dict):
        carrito_sesion = {}

    # Preparar las variables para mostrar los productos y su total.
    productos_carrito = []
    total_productos = Decimal("0.00")

    # Recorrer los productos guardados en la sesión.
    for producto_id, cantidad_guardada in list(carrito_sesion.items()):

        # Validar que el identificador del producto sea un número.
        try:
            producto_id_validado = int(producto_id)

        except (ValueError, TypeError):
            carrito_sesion.pop(producto_id, None)
            continue

        # Buscar el producto solamente si está disponible y tiene inventario.
        producto = Producto.objects.filter(
            id=producto_id_validado,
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
            messages.warning(
                request,
                f"La cantidad de {producto.nombre} se ajustó al inventario disponible."
            )

        # Calcular el subtotal del producto.
        subtotal = producto.precio * cantidad
        total_productos += subtotal

        # Guardar la información para mostrar el producto.
        productos_carrito.append({
            "producto": producto,
            "cantidad": cantidad,
            "subtotal": subtotal,
        })

        # Actualizar la cantidad validada en la sesión.
        carrito_sesion[str(producto.id)] = cantidad

        # Eliminar la clave anterior cuando tenía otro formato.
        if producto_id != str(producto.id):
            carrito_sesion.pop(producto_id, None)

    # Actualizar el carrito de productos de la sesión.
    request.session["carrito"] = carrito_sesion

    # Preparar la lista de citas y el total de los servicios.
    citas_carrito = []
    total_servicios = Decimal("0.00")

    # Consultar las citas únicamente cuando el usuario haya iniciado sesión.
    if request.user.is_authenticated:

        # Obtener las reservas disponibles del usuario.
        citas_carrito = list(
            obtener_citas_disponibles(request.user)
        )

        # Calcular el valor de todos los servicios reservados.
        total_servicios = sum(
            (cita.servicio.precio for cita in citas_carrito),
            Decimal("0.00")
        )

    # Calcular un único total para productos y servicios.
    total_general = total_productos + total_servicios

    # Mostrar los productos y las reservas en el mismo carrito.
    return render(request, "pedidos/carrito.html", {
        "productos_carrito": productos_carrito,
        "total": total_productos,
        "total_productos": total_productos,
        "citas_carrito": citas_carrito,
        "total_servicios": total_servicios,
        "total_general": total_general,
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

    # Comprobar que el producto tenga inventario suficiente.
    if producto.stock < 1:
        messages.error(
            request,
            "Este producto no tiene unidades disponibles."
        )
        return redirect("catalogo")

    # Obtener los productos guardados en el carrito.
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
    if cantidad > producto.stock or not producto.disponible:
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


# Confirmar la compra de productos y servicios en un solo pedido.
@login_required
def confirmar_pedido(request):

    # Obtener los productos almacenados en la sesión.
    carrito_sesion = request.session.get("carrito", {})

    # Validar que el carrito tenga el formato esperado.
    if not isinstance(carrito_sesion, dict):
        carrito_sesion = {}

    # Preparar un diccionario para almacenar las cantidades validadas.
    cantidades = {}

    # Validar individualmente todas las cantidades de la sesión.
    for producto_id, cantidad_guardada in carrito_sesion.items():

        # Validar que el identificador sea un número entero.
        try:
            producto_id_validado = int(producto_id)

        except (ValueError, TypeError):
            messages.error(
                request,
                "El carrito contiene un producto con identificador inválido."
            )
            return redirect("carrito")

        # Validar que la cantidad sea un entero mayor que cero.
        cantidad = convertir_cantidad(cantidad_guardada)

        # Detener la compra si alguna cantidad es inválida.
        if cantidad is None:
            messages.error(
                request,
                "El carrito contiene cantidades inválidas."
            )
            return redirect("carrito")

        # Guardar únicamente las cantidades válidas.
        cantidades[str(producto_id_validado)] = cantidad

    # Consultar los productos que siguen disponibles.
    productos = Producto.objects.filter(
        id__in=cantidades.keys(),
        disponible=True
    )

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

    # Preparar el resumen de los productos.
    productos_carrito = []
    total_productos = Decimal("0.00")

    # Recorrer los productos y calcular sus subtotales.
    for producto_id, cantidad in cantidades.items():

        # Obtener el producto correspondiente.
        producto = productos_por_id[producto_id]

        # Comprobar que exista inventario suficiente.
        if producto.stock < cantidad:
            messages.error(
                request,
                f"No hay suficientes unidades de {producto.nombre}."
            )
            return redirect("carrito")

        # Calcular el subtotal usando el precio del modelo.
        subtotal = producto.precio * cantidad
        total_productos += subtotal

        # Guardar la información para mostrar el resumen.
        productos_carrito.append({
            "producto": producto,
            "cantidad": cantidad,
            "subtotal": subtotal,
        })

    # Consultar las reservas disponibles para el pedido.
    citas_carrito = list(
        obtener_citas_disponibles(request.user)
    )

    # Calcular el total correspondiente a los servicios.
    total_servicios = sum(
        (cita.servicio.precio for cita in citas_carrito),
        Decimal("0.00")
    )

    # Comprobar que exista al menos un producto o una reserva.
    if not productos_carrito and not citas_carrito:
        messages.error(
            request,
            "No tienes productos ni servicios pendientes de compra."
        )
        return redirect("carrito")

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

    # Exigir dirección solamente cuando se compren productos.
    requiere_direccion = bool(productos_carrito)

    # Preparar el formulario de confirmación del pedido.
    form = ConfirmarPedidoForm(
        request.POST or None,
        initial={"direccion_entrega": direccion},
        requiere_direccion=requiere_direccion
    )

    # Procesar la compra cuando se envíe un formulario válido.
    if request.method == "POST" and form.is_valid():

        # Iniciar una transacción para proteger el registro y el inventario.
        with transaction.atomic():

            # Bloquear los productos mientras se valida la compra.
            productos_bloqueados = Producto.objects.select_for_update().filter(
                id__in=cantidades.keys(),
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

                # Obtener el producto bloqueado.
                producto = productos_por_id[producto_id]

                # Impedir que se compre más de lo que existe en inventario.
                if producto.stock < cantidad:
                    messages.error(
                        request,
                        f"No hay suficientes unidades de {producto.nombre}."
                    )
                    return redirect("carrito")

            # Bloquear las reservas para evitar registrarlas dos veces.
            citas_bloqueadas = list(
                obtener_citas_disponibles(request.user).select_for_update()
            )

            # Comprobar que las reservas sigan disponibles.
            identificadores_anteriores = {
                cita.id for cita in citas_carrito
            }

            identificadores_actuales = {
                cita.id for cita in citas_bloqueadas
            }

            if identificadores_anteriores != identificadores_actuales:
                messages.error(
                    request,
                    "Una de tus reservas cambió. Revisa nuevamente el carrito."
                )
                return redirect("carrito")

            # Calcular nuevamente el total con los datos actuales.
            total_pedido = Decimal("0.00")

            # Sumar el valor de los productos.
            for producto_id, cantidad in cantidades.items():
                producto = productos_por_id[producto_id]
                total_pedido += producto.precio * cantidad

            # Sumar el valor de los servicios reservados.
            for cita in citas_bloqueadas:
                total_pedido += cita.servicio.precio

            # Guardar el pedido con los datos del formulario.
            pedido = form.save(commit=False)
            pedido.cliente = request.user
            pedido.total = total_pedido
            pedido.save()

            # Registrar los detalles de los productos y descontar inventario.
            for producto_id, cantidad in cantidades.items():

                # Obtener el producto bloqueado.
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

            # Registrar cada servicio como parte del mismo pedido.
            for cita in citas_bloqueadas:

                # Guardar el nombre y precio del servicio al momento de la compra.
                DetalleServicioPedido.objects.create(
                    pedido=pedido,
                    cita=cita,
                    nombre_servicio=cita.servicio.nombre,
                    precio_unitario=cita.servicio.precio
                )

            # Programar el correo para después de confirmar la transacción.
            transaction.on_commit(
                lambda: enviar_confirmacion_pedido(pedido)
            )

        # Vaciar el carrito de productos después de completar la compra.
        request.session["carrito"] = {}

        # Informar que el pedido fue registrado.
        messages.success(
            request,
            f"Tu pedido #{pedido.id} fue registrado correctamente."
        )

        # Mostrar el comprobante del pedido registrado.
        return redirect("detalle_pedido", pedido_id=pedido.id)

    # Calcular un total conjunto para mostrarlo en el formulario.
    total_general = total_productos + total_servicios

    # Mostrar el formulario y el resumen de la compra.
    return render(request, "pedidos/confirmar_pedido.html", {
        "form": form,
        "productos_carrito": productos_carrito,
        "citas_carrito": citas_carrito,
        "total": total_productos,
        "total_productos": total_productos,
        "total_servicios": total_servicios,
        "total_general": total_general,
        "requiere_direccion": requiere_direccion,
    })


# Mostrar los pedidos del cliente autenticado.
@login_required
def mis_pedidos(request):

    # Consultar únicamente los pedidos del usuario actual.
    pedidos = Pedido.objects.filter(
        cliente=request.user
    ).order_by(
        "-id"
    )

    # Mostrar el historial de compras.
    return render(request, "pedidos/mis_pedidos.html", {
        "pedidos": pedidos,
    })


# Consultar los detalles de un pedido.
@login_required
def detalle_pedido(request, pedido_id):

    # Buscar el pedido y sus detalles de productos y servicios.
    # Comprobar también que pertenezca al usuario autenticado.
    pedido = get_object_or_404(
        Pedido.objects.prefetch_related(
            "detalles",
            "detalles_servicios__cita__mascota",
            "detalles_servicios__cita__servicio"
        ),
        id=pedido_id,
        cliente=request.user
    )

    # Mostrar la información del pedido.
    return render(request, "pedidos/detalle_pedido.html", {
        "pedido": pedido,
    })