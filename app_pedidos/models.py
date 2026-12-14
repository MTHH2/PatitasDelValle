
# Importar la configuración de usuarios de Django.
from django.conf import settings

# Importar las herramientas para crear modelos.
from django.db import models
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

    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="pedidos"
    )
    creado_en = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(
        max_length=10,
        choices=ESTADOS,
        default="PENDIENTE"
    )
    metodo_pago = models.CharField(
        max_length=15,
        choices=METODOS_PAGO,
        default="CONTRAENTREGA"
    )
    direccion_entrega = models.CharField(max_length=200)
    notas = models.CharField(max_length=200, blank=True)
    total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)]
    )

    # Configurar el orden y las restricciones numéricas.
    class Meta:
        ordering = ["-creado_en"]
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
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name="detalles"
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT
    )
    nombre_producto = models.CharField(max_length=120)
    precio_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )
    cantidad = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    # Configurar las restricciones numéricas.
    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(precio_unitario__gt=0),
                name="detalle_precio_mayor_cero"
            ),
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
