
from django.urls import path
from . import views

urlpatterns = [
    path("", views.servicios_agenda, name="servicios_agenda"),
    path("agendar/<int:servicio_id>/", views.agendar_cita, name="agendar_cita"),
    path("mis-citas/", views.mis_citas, name="mis_citas"),
    path("cancelar/<int:cita_id>/", views.cancelar_cita, name="cancelar_cita"),
]
