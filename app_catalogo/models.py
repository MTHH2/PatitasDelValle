# Importar las herramientas para crear modelos.
from django.db import models 

# Definir las categorías de los productos.
class Categoria(models.Model):
    nombre = models.CharField(max_length=60, unique=True, verbose_name="Nombre de la categoría")  # Guardar el nombre único de la categoría.
    descripcion = models.CharField(max_length=200, blank=True, verbose_name="Descripción")  # Guardar una descripción opcional.

    # Configurar cómo se muestran las categorías.
    class Meta:
        verbose_name = "categoría"  # Mostrar el nombre en singular.
        verbose_name_plural = "categorías"  # Mostrar el nombre en plural.
        ordering = ["nombre"]  # Ordenar las categorías por nombre.

    # Mostrar el nombre de la categoría.
    def __str__(self):
        return self.nombre  # Devolver el nombre.

# Definir los productos disponibles en la tienda.
class Producto(models.Model):
    nombre = models.CharField(max_length=120)  # Guardar el nombre del producto.
    descripcion = models.TextField(blank=True, verbose_name="Descripción")  # Guardar una descripción opcional.
    precio = models.DecimalField(max_digits=10, decimal_places=2)  # Guardar el precio con dos decimales.
    stock = models.PositiveIntegerField(default=0, verbose_name="Unidades en inventario")  # Guardar las unidades disponibles.
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, verbose_name="Categoría")  # Relacionar el producto con su categoría.
    imagen = models.ImageField(upload_to="productos/", blank=True)  # Guardar la ruta de la imagen del producto.
    disponible = models.BooleanField(default=True)  # Indicar si el producto está disponible.
    creado_en = models.DateTimeField(auto_now_add=True)  # Registrar la fecha de creación.

    # Configurar el orden de los productos.
    class Meta:
        ordering = ["nombre"]  # Ordenar los productos por nombre.

    # Mostrar el nombre del producto.
    def __str__(self):
        return self.nombre  # Devolver el nombre.

# Definir los servicios ofrecidos para las mascotas.
class Servicio(models.Model):
    # Establecer los tipos de servicios disponibles.
    TIPOS = [
        ("PELUQUERIA", "Peluquería"),  # Registrar el servicio de peluquería.
        ("VETERINARIA", "Veterinaria"),  # Registrar el servicio de veterinaria.
        ("PASEO", "Paseo"),  # Registrar el servicio de paseo.
    ]

    nombre = models.CharField(max_length=120)  # Guardar el nombre del servicio.
    tipo = models.CharField(max_length=12, choices=TIPOS)  # Guardar el tipo de servicio.
    descripcion = models.TextField(blank=True, verbose_name="Descripción")  # Guardar una descripción opcional.
    precio = models.DecimalField(max_digits=10, decimal_places=2)  # Guardar el precio del servicio.
    duracion_minutos = models.PositiveIntegerField(default=60, verbose_name="Duración (minutos)")  # Guardar la duración del servicio.
    imagen = models.ImageField(upload_to="servicios/", blank=True)  # Guardar la ruta de la imagen del servicio.
    activo = models.BooleanField(default=True)  # Indicar si el servicio está activo.

    # Configurar el orden de los servicios.
    class Meta:
        ordering = ["tipo", "nombre"]  # Ordenar por tipo y nombre.

    # Mostrar el nombre y el tipo del servicio.
    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_display()})"  # Devolver el nombre y el tipo.