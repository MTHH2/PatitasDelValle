
from django.test import TestCase
from django.urls import reverse
from decimal import Decimal

from .models import Categoria, Producto, Servicio


class CatalogoTests(TestCase):

    def setUp(self):
        # Crear una categoría para los productos.
        self.categoria = Categoria.objects.create(
            nombre="Accesorios",
            descripcion="Accesorios para mascotas"
        )

        # Crear productos disponibles y no disponibles.
        self.producto = Producto.objects.create(
            nombre="Collar azul",
            descripcion="Collar ajustable para perro",
            precio=Decimal("25000.00"),
            stock=10,
            categoria=self.categoria,
            disponible=True
        )

        Producto.objects.create(
            nombre="Correa roja",
            descripcion="Correa para paseo",
            precio=Decimal("30000.00"),
            stock=0,
            categoria=self.categoria,
            disponible=True
        )

        Producto.objects.create(
            nombre="Juguete",
            descripcion="Juguete para perro",
            precio=Decimal("15000.00"),
            stock=5,
            categoria=self.categoria,
            disponible=False
        )

    def test_mostrar_productos_disponibles(self):
        # Consultar el catálogo.
        respuesta = self.client.get(reverse("catalogo"))

        # Validar que solo aparezcan productos disponibles y con stock.
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Collar azul")
        self.assertNotContains(respuesta, "Correa roja")
        self.assertNotContains(respuesta, "Juguete")

    def test_buscar_producto_por_nombre(self):
        # Buscar un producto por su nombre.
        respuesta = self.client.get(
            reverse("catalogo"),
            {"buscar": "Collar"}
        )

        # Validar que aparezca el resultado.
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Collar azul")

    def test_buscar_producto_por_descripcion(self):
        # Buscar un producto por una palabra de su descripción.
        respuesta = self.client.get(
            reverse("catalogo"),
            {"buscar": "ajustable"}
        )

        # Validar que aparezca el producto.
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Collar azul")

    def test_filtrar_productos_por_categoria(self):
        # Filtrar el catálogo por una categoría.
        respuesta = self.client.get(
            reverse("catalogo"),
            {"categoria": str(self.categoria.id)}
        )

        # Validar que se muestre el producto correspondiente.
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Collar azul")

    def test_detalle_producto_disponible(self):
        # Consultar el detalle de un producto disponible.
        respuesta = self.client.get(
            reverse("detalle_producto", args=[self.producto.id])
        )

        # Validar que se cargue correctamente.
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Collar azul")

    def test_detalle_producto_no_disponible(self):
        # Crear un producto que no esté disponible.
        producto = Producto.objects.create(
            nombre="Producto oculto",
            precio=Decimal("10000.00"),
            stock=5,
            categoria=self.categoria,
            disponible=False
        )

        # Validar que no se pueda consultar su detalle.
        respuesta = self.client.get(
            reverse("detalle_producto", args=[producto.id])
        )

        self.assertEqual(respuesta.status_code, 404)


class ServiciosTests(TestCase):

    def setUp(self):
        # Crear un servicio activo y otro inactivo.
        self.servicio = Servicio.objects.create(
            nombre="Baño y peluquería",
            tipo="PELUQUERIA",
            descripcion="Servicio de baño para mascotas",
            precio=Decimal("40000.00"),
            duracion_minutos=60,
            activo=True
        )

        Servicio.objects.create(
            nombre="Servicio inactivo",
            tipo="PASEO",
            precio=Decimal("20000.00"),
            duracion_minutos=30,
            activo=False
        )

    def test_mostrar_servicios_activos(self):
        # Consultar los servicios disponibles.
        respuesta = self.client.get(reverse("servicios"))

        # Validar que solo aparezcan los servicios activos.
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Baño y peluquería")
        self.assertNotContains(respuesta, "Servicio inactivo")
