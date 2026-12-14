
# Importar los mensajes para informar el resultado de las operaciones.
from django.contrib import messages

# Importar el decorador para exigir que el usuario haya iniciado sesión.
from django.contrib.auth.decorators import login_required

# Importar las herramientas para mostrar páginas y buscar registros.
from django.shortcuts import render, redirect, get_object_or_404

# Importar el decorador para permitir únicamente solicitudes POST.
from django.views.decorators.http import require_POST

# Importar el modelo de servicios del catálogo.
from app_catalogo.models import Servicio

# Importar el modelo de detalles de servicios incluidos en pedidos.
from app_pedidos.models import DetalleServicioPedido

# Importar el formulario para reservar citas.
from .forms import CitaForm

# Importar el modelo de citas.
from .models import Cita


# Mostrar los servicios disponibles para las mascotas.
def servicios_agenda(request):

    # Consultar únicamente los servicios que están activos.
    servicios = Servicio.objects.filter(activo=True)

    # Mostrar los servicios disponibles.
    return render(request, "app_agenda/servicios_agenda.html", {
        "servicios": servicios
    })


# Registrar una cita para el usuario autenticado.
@login_required
def agendar_cita(request, servicio_id):

    # Buscar el servicio y comprobar que esté activo.
    servicio = get_object_or_404(
        Servicio,
        id=servicio_id,
        activo=True
    )

    # Preparar el formulario con el usuario y el servicio seleccionado.
    # Estos datos permiten validar las mascotas y los horarios disponibles.
    form = CitaForm(
        request.POST or None,
        usuario=request.user,
        servicio=servicio
    )

    # Procesar la reserva cuando se envíe un formulario válido.
    if request.method == "POST" and form.is_valid():

        # Preparar la cita sin guardarla todavía.
        cita = form.save(commit=False)

        # Relacionar la reserva con el usuario autenticado.
        cita.cliente = request.user

        # Relacionar la reserva con el servicio seleccionado.
        cita.servicio = servicio

        # Guardar la cita con su mascota, fecha y hora.
        cita.save()

        # Informar que la reserva fue registrada correctamente.
        messages.success(
            request,
            "Tu cita fue registrada correctamente y agregada a tus reservas."
        )

        # Redirigir al carrito para consultar el servicio reservado.
        return redirect("carrito")

    # Mostrar el formulario cuando todavía no se ha enviado
    # o cuando contiene errores de validación.
    return render(request, "app_agenda/agendar_cita.html", {
        "form": form,
        "servicio": servicio
    })


# Mostrar las citas registradas por el usuario autenticado.
@login_required
def mis_citas(request):

    # Consultar las citas del usuario y cargar sus relaciones.
    citas = Cita.objects.filter(
        cliente=request.user
    ).select_related(
        "mascota",
        "servicio"
    )

    # Mostrar el historial de citas.
    return render(request, "app_agenda/mis_citas.html", {
        "citas": citas
    })


# Cancelar una cita del usuario autenticado.
@login_required
@require_POST
def cancelar_cita(request, cita_id):

    # Buscar la cita y comprobar que pertenezca al usuario.
    cita = get_object_or_404(
        Cita,
        id=cita_id,
        cliente=request.user
    )

    # Comprobar si la reserva ya forma parte de un pedido.
    detalle_pedido = DetalleServicioPedido.objects.filter(
        cita=cita
    ).select_related(
        "pedido"
    ).first()

    # Impedir cancelar una reserva que ya está incluida en una compra.
    if detalle_pedido:

        messages.error(
            request,
            "Esta reserva ya forma parte del pedido "
            f"#{detalle_pedido.pedido.id}. No puedes cancelarla desde "
            "el historial de citas."
        )

        return redirect("mis_citas")

    # Permitir la cancelación únicamente de citas solicitadas o confirmadas.
    if cita.estado in ["SOLICITADA", "CONFIRMADA"]:

        # Actualizar el estado sin eliminar el historial de la cita.
        cita.estado = "CANCELADA"
        cita.save(update_fields=["estado"])

        # Informar que la cita fue cancelada.
        messages.success(request, "La cita fue cancelada.")

    else:

        # Informar cuando la cita ya no pueda cancelarse.
        messages.error(request, "Esta cita no se puede cancelar.")

    # Volver al historial de citas.
    return redirect("mis_citas")
