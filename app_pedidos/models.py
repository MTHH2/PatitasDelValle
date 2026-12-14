
# Importar la configuración de usuarios de Django.
from django.conf import settings

# Importar las herramientas para crear modelos.
from django.db import models

# Importar los validadores para controlar los precios y cantidades.
from django.core.validators import MinValueValidator

# Importar el modelo de productos del catálogo.
from app_catalogo.models import Producto


# Definir los pedidos realizados por los clientes.
class Pedido(models.Model):

    # Establecer los estados posibles de un pedido.
    ESTADOS = [
        ("PENDIENTE", "Pendiente"),
        ("PAGADO", "Pagado"),
        ("ENVIADO", "Enviado"),
        ("ENTREGADO", "Entregado"),
        ("CANCELADO", "Cancelado"),
    ]

    # Establecer los métodos de pago disponibles.
    METODOS_PAGO = [
        ("CONTRAENTREGA", "Pago contra entrega"),
        ("TRANSFERENCIA", "Transferencia bancaria"),
    ]

    # Relacionar el pedido con el cliente que realizó la compra.
    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="pedidos"
    )

    # Registrar automáticamente la fecha de creación del pedido.
    creado_en = models.DateTimeField(auto_now_add=True)

    # Guardar el estado actual del pedido.
    estado = models.CharField(
        max_length=10,
        choices=ESTADOS,
        default="PENDIENTE"
    )

    # Guardar el método de pago seleccionado por el cliente.
    metodo_pago = models.CharField(
        max_length=15,
        choices=METODOS_PAGO,
        default="CONTRAENTREGA"
    )

    # Guardar la dirección donde se entregarán los productos.
    direccion_entrega = models.CharField(max_length=200)

    # Guardar las indicaciones adicionales del pedido.
    notas = models.CharField(max_length=200, blank=True)

    # Guardar el total de productos y servicios del pedido.
    # El valor debe ser cero o mayor.
    total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)]
    )

    # Configurar el orden y las restricciones numéricas.
    class Meta:
        ordering = ["-creado_en"]

        # Impedir que la base de datos registre totales negativos.
        constraints = [
            models.CheckConstraint(
                condition=models.Q(total__gte=0),
                name="pedido_total_no_negativo"
            ),
        ]

    # Mostrar el número del pedido y su cliente.
    def __str__(self):
        return f"Pedido #{self.id} de {self.cliente.username}"


# Definir los productos incluidos en cada pedido.
class DetallePedido(models.Model):

    # Relacionar el detalle con su pedido.
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name="detalles"
    )

    # Relacionar el detalle con el producto comprado.
    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT
    )

    # Conservar el nombre del producto al momento de la compra.
    nombre_producto = models.CharField(max_length=120)

    # Conservar el precio unitario del producto comprado.
    precio_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )

    # Guardar la cantidad de unidades compradas.
    cantidad = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    # Configurar las restricciones numéricas.
    class Meta:
        constraints = [
            # Exigir que el precio unitario sea mayor que cero.
            models.CheckConstraint(
                condition=models.Q(precio_unitario__gt=0),
                name="detalle_precio_mayor_cero"
            ),

            # Exigir que la cantidad sea mayor que cero.
            models.CheckConstraint(
                condition=models.Q(cantidad__gt=0),
                name="detalle_cantidad_mayor_cero"
            ),
        ]

    # Calcular el subtotal del detalle del pedido.
    @property
    def subtotal(self):
        return self.precio_unitario * self.cantidad

    # Mostrar la cantidad y el nombre del producto.
    def __str__(self):
        return f"{self.cantidad} x {self.nombre_producto}"


# Definir los servicios reservados que se cobran dentro de un pedido.
class DetalleServicioPedido(models.Model):

    # Relacionar el servicio reservado con el pedido.
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name="detalles_servicios"
    )

    # Relacionar el detalle con la cita que se está cobrando.
    # OneToOneField impide que una misma cita se cobre en dos pedidos.
    cita = models.OneToOneField(
        "app_agenda.Cita",
        on_delete=models.PROTECT,
        related_name="detalle_pedido"
    )

    # Conservar el nombre del servicio al momento de la compra.
    nombre_servicio = models.CharField(max_length=120)

    # Guardar el precio del servicio al momento de la compra.
    # Exigir que sea mayor que cero.
    precio_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )

    # Configurar las restricciones numéricas.
    class Meta:
        constraints = [
            # Impedir que se registre un servicio con precio cero o negativo.
            models.CheckConstraint(
                condition=models.Q(precio_unitario__gt=0),
                name="detalle_servicio_precio_mayor_cero"
            ),
        ]

    # Calcular el subtotal del servicio reservado.
    # Cada reserva representa una unidad del servicio.
    @property
    def subtotal(self):
        return self.precio_unitario

    # Mostrar el nombre del servicio y el número del pedido.
    def __str__(self):
        return f"{self.nombre_servicio} - Pedido #{self.pedido.id}"
