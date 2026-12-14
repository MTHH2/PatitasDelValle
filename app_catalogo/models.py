
# Importar las herramientas para crear modelos.
from django.db import models

# Importar los validadores para controlar los valores numéricos.
from django.core.validators import MinValueValidator


# Definir las categorías de los productos.
class Categoria(models.Model):
    # Guardar el nombre único de la categoría.
    nombre = models.CharField(
        max_length=60,
        unique=True,
        verbose_name="Nombre de la categoría"
    )

    # Guardar una descripción opcional de la categoría.
    descripcion = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Descripción"
    )

    # Configurar cómo se muestran las categorías.
    class Meta:
        verbose_name = "categoría"
        verbose_name_plural = "categorías"
        ordering = ["nombre"]

    # Mostrar el nombre de la categoría.
    def __str__(self):
        return self.nombre


# Definir los productos disponibles en la tienda.
class Producto(models.Model):
    # Guardar el nombre del producto.
    nombre = models.CharField(max_length=120)

    # Guardar una descripción opcional del producto.
    descripcion = models.TextField(
        blank=True,
        verbose_name="Descripción"
    )

    # Guardar el precio y exigir que sea mayor que cero.
    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )

    # Guardar las unidades disponibles en el inventario.
    # PositiveIntegerField impide cantidades negativas.
    stock = models.PositiveIntegerField(
        default=0,
        verbose_name="Unidades en inventario"
    )

    # Relacionar el producto con su categoría.
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        verbose_name="Categoría"
    )

    # Guardar la ruta de la imagen del producto.
    imagen = models.ImageField(
        upload_to="productos/",
        blank=True
    )

    # Indicar si el producto está disponible para la venta.
    disponible = models.BooleanField(default=True)

    # Registrar automáticamente la fecha de creación.
    creado_en = models.DateTimeField(auto_now_add=True)

    # Configurar el orden y las restricciones numéricas.
    class Meta:
        ordering = ["nombre"]

        # Aplicar restricciones directamente en la base de datos.
        constraints = [
            # Impedir que se registren productos sin un precio positivo.
            models.CheckConstraint(
                condition=models.Q(precio__gt=0),
                name="producto_precio_mayor_cero"
            ),

            # Impedir que el inventario tenga valores negativos.
            models.CheckConstraint(
                condition=models.Q(stock__gte=0),
                name="producto_stock_no_negativo"
            ),
        ]

    # Mostrar el nombre del producto.
    def __str__(self):
        return self.nombre


# Definir los servicios ofrecidos para las mascotas.
class Servicio(models.Model):

    # Establecer los tipos de servicios disponibles.
    TIPOS = [
        ("PELUQUERIA", "Peluquería"),
        ("VETERINARIA", "Veterinaria"),
        ("PASEO", "Paseo"),
    ]

    # Guardar el nombre del servicio.
    nombre = models.CharField(max_length=120)

    # Guardar el tipo de servicio seleccionado.
    tipo = models.CharField(
        max_length=12,
        choices=TIPOS
    )

    # Guardar una descripción opcional del servicio.
    descripcion = models.TextField(
        blank=True,
        verbose_name="Descripción"
    )

    # Guardar el precio y exigir que sea mayor que cero.
    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )

    # Guardar la duración en minutos.
    # Exigir como mínimo un minuto para evitar duraciones inválidas.
    duracion_minutos = models.PositiveIntegerField(
        default=60,
        validators=[MinValueValidator(1)],
        verbose_name="Duración (minutos)"
    )

    # Guardar la ruta de la imagen del servicio.
    imagen = models.ImageField(
        upload_to="servicios/",
        blank=True
    )

    # Indicar si el servicio está activo.
    activo = models.BooleanField(default=True)

    # Configurar el orden y las restricciones numéricas.
    class Meta:
        ordering = ["tipo", "nombre"]

        # Proteger los valores numéricos desde la base de datos.
        constraints = [
            # Impedir que un servicio tenga precio cero o negativo.
            models.CheckConstraint(
                condition=models.Q(precio__gt=0),
                name="servicio_precio_mayor_cero"
            ),

            # Impedir que la duración sea cero o negativa.
            models.CheckConstraint(
                condition=models.Q(duracion_minutos__gt=0),
                name="servicio_duracion_mayor_cero"
            ),
        ]

    # Mostrar el nombre y el tipo del servicio.
    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_display()})"
