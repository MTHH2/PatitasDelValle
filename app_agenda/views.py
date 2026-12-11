
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from app_catalogo.models import Servicio
from .forms import CitaForm
from .models import Cita


def servicios_agenda(request):
    servicios = Servicio.objects.filter(activo=True)

    return render(request, "app_agenda/servicios_agenda.html", {
        "servicios": servicios
    })


@login_required
def agendar_cita(request, servicio_id):
    servicio = get_object_or_404(Servicio, id=servicio_id, activo=True)

    form = CitaForm(
        request.POST or None,
        usuario=request.user,
        servicio=servicio
    )

    if request.method == "POST" and form.is_valid():
        cita = form.save(commit=False)
        cita.cliente = request.user
        cita.servicio = servicio
        cita.save()

        messages.success(request, "Tu cita fue registrada correctamente.")
        return redirect("mis_citas")

    return render(request, "app_agenda/agendar_cita.html", {
        "form": form,
        "servicio": servicio
    })


@login_required
def mis_citas(request):
    citas = Cita.objects.filter(
        cliente=request.user
    ).select_related("mascota", "servicio")

    return render(request, "app_agenda/mis_citas.html", {
        "citas": citas
    })


@login_required
@require_POST
def cancelar_cita(request, cita_id):
    cita = get_object_or_404(
        Cita,
        id=cita_id,
        cliente=request.user
    )

    if cita.estado in ["SOLICITADA", "CONFIRMADA"]:
        cita.estado = "CANCELADA"
        cita.save(update_fields=["estado"])
        messages.success(request, "La cita fue cancelada.")
    else:
        messages.error(request, "Esta cita no se puede cancelar.")

    return redirect("mis_citas")
