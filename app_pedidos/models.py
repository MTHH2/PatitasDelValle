# Importar la configuración de usuarios de Django.
from django.conf import settings  # Permitir relacionar los pedidos con los usuarios.

# Importar las herramientas para crear modelos.
from django.db import models  # Permitir definir campos y relaciones.

# Importar el modelo de productos del catálogo.
from app_catalogo.models import Producto  # Permitir relacionar los detalles con los productos.

# Definir los pedidos realizados por los clientes.
class Pedido(models.Model):
    # Establecer los estados posibles de un pedido.
    ESTADOS = [
        ("PENDIENTE", "Pendiente"),  # Indicar que el pedido está pendiente.
        ("PAGADO", "Pagado"),  # Indicar que el pedido fue pagado.
        ("ENVIADO", "Enviado"),  # Indicar que el pedido fue enviado.
        ("ENTREGADO", "Entregado"),  # Indicar que el pedido fue entregado.
        ("CANCELADO", "Cancelado"),  # Indicar que el pedido fue cancelado.
    ]

    # Establecer los métodos de pago disponibles.
    METODOS_PAGO = [
        ("CONTRAENTREGA", "Pago contra entrega"),  # Registrar el pago contra entrega.
        ("TRANSFERENCIA", "Transferencia bancaria"),  # Registrar el pago por transferencia.
    ]

    cliente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="pedidos")  # Relacionar el pedido con su cliente.
    creado_en = models.DateTimeField(auto_now_add=True)  # Registrar la fecha de creación del pedido.
    estado = models.CharField(max_length=10, choices=ESTADOS, default="PENDIENTE")  # Guardar el estado actual del pedido.
    metodo_pago = models.CharField(max_length=15, choices=METODOS_PAGO, default="CONTRAENTREGA")  # Guardar el método de pago.
    direccion_entrega = models.CharField(max_length=200)  # Guardar la dirección donde se entregará el pedido.
    notas = models.CharField(max_length=200, blank=True)  # Guardar observaciones opcionales del cliente.
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)  # Guardar el valor total del pedido.

    # Configurar el orden de los pedidos.
    class Meta:
        ordering = ["-creado_en"]  # Mostrar primero los pedidos más recientes.

    # Mostrar el número del pedido y su cliente.
    def __str__(self):
        return f"Pedido #{self.id} de {self.cliente.username}"  # Devolver la identificación del pedido.

# Definir los productos incluidos en cada pedido.
class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name="detalles")  # Relacionar el detalle con su pedido.
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)  # Relacionar el detalle con el producto.
    nombre_producto = models.CharField(max_length=120)  # Guardar el nombre del producto al realizar la compra.
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)  # Guardar el precio del producto al comprarlo.
    cantidad = models.PositiveIntegerField()  # Guardar la cantidad de unidades compradas.

    # Calcular el subtotal del detalle del pedido.
    @property #propiedad para que se pueda acceder como atributo
    def subtotal(self):
        return self.precio_unitario * self.cantidad  # Multiplicar el precio por la cantidad.

    # Mostrar la cantidad y el nombre del producto.
    def __str__(self):
        return f"{self.cantidad} x {self.nombre_producto}"  # Devolver el resumen del detalle.