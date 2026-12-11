
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from app_catalogo.models import Categoria, Producto
from .models import Pedido, DetallePedido


Usuario = get_user_model()


class CarritoTests(TestCase):

    def setUp(self):
        # Crear un usuario y un producto para las pruebas.
        self.usuario = Usuario.objects.create_user(
            username="cliente",
            password="Prueba123!segura"
        )

        self.categoria = Categoria.objects.create(
            nombre="Accesorios"
        )

        self.producto = Producto.objects.create(
            nombre="Collar azul",
            descripcion="Collar ajustable",
            precio=Decimal("25000.00"),
            stock=10,
            categoria=self.categoria,
            disponible=True
        )

    def test_agregar_producto_al_carrito(self):
        # Agregar dos unidades al carrito.
        respuesta = self.client.post(
            reverse("agregar_carrito", args=[self.producto.id]),
            {"cantidad": 2}
        )

        # Validar que el producto quede guardado en la sesión.
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(
            self.client.session["carrito"][str(self.producto.id)],
            2
        )

    def test_no_agregar_mas_unidades_que_el_stock(self):
        # Intentar agregar más unidades de las disponibles.
        respuesta = self.client.post(
            reverse("agregar_carrito", args=[self.producto.id]),
            {"cantidad": 20}
        )

        # Validar que no se agregue el producto.
        self.assertEqual(respuesta.status_code, 302)
        self.assertNotIn("carrito", self.client.session)

    def test_no_agregar_cantidad_cero(self):
        # Intentar agregar una cantidad inválida.
        respuesta = self.client.post(
            reverse("agregar_carrito", args=[self.producto.id]),
            {"cantidad": 0}
        )

        # Validar que el carrito permanezca vacío.
        self.assertEqual(respuesta.status_code, 302)
        self.assertNotIn("carrito", self.client.session)

    def test_mostrar_total_del_carrito(self):
        # Guardar dos unidades del producto en la sesión.
        sesion = self.client.session
        sesion["carrito"] = {str(self.producto.id): 2}
        sesion.save()

        # Consultar el carrito.
        respuesta = self.client.get(reverse("carrito"))

        # Validar el total y los productos mostrados.
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.context["total"], Decimal("50000.00"))
        self.assertEqual(len(respuesta.context["productos_carrito"]), 1)

    def test_actualizar_cantidad_del_carrito(self):
        # Guardar una unidad inicial en el carrito.
        sesion = self.client.session
        sesion["carrito"] = {str(self.producto.id): 1}
        sesion.save()

        # Actualizar la cantidad del producto.
        respuesta = self.client.post(
            reverse("actualizar_carrito", args=[self.producto.id]),
            {"cantidad": 3}
        )

        # Validar que la nueva cantidad quede guardada.
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(
            self.client.session["carrito"][str(self.producto.id)],
            3
        )

    def test_eliminar_producto_del_carrito(self):
        # Guardar el producto en el carrito.
        sesion = self.client.session
        sesion["carrito"] = {str(self.producto.id): 2}
        sesion.save()

        # Eliminar el producto del carrito.
        respuesta = self.client.post(
            reverse("eliminar_carrito", args=[self.producto.id])
        )

        # Validar que el producto ya no esté en la sesión.
        self.assertEqual(respuesta.status_code, 302)
        self.assertNotIn(str(self.producto.id), self.client.session["carrito"])


class PedidoTests(TestCase):

    def setUp(self):
        # Crear los usuarios para las pruebas de pedidos.
        self.usuario = Usuario.objects.create_user(
            username="comprador",
            password="Prueba123!segura"
        )

        self.otro_usuario = Usuario.objects.create_user(
            username="otrocliente",
            password="Prueba123!segura"
        )

        # Crear un producto para realizar el pedido.
        self.categoria = Categoria.objects.create(
            nombre="Alimentos"
        )

        self.producto = Producto.objects.create(
            nombre="Concentrado para perro",
            descripcion="Alimento para mascotas",
            precio=Decimal("85000.00"),
            stock=10,
            categoria=self.categoria,
            disponible=True
        )

        # Iniciar sesión con el comprador.
        self.client.login(
            username="comprador",
            password="Prueba123!segura"
        )

    def test_confirmar_pedido_y_descontar_inventario(self):
        # Guardar dos unidades en el carrito.
        sesion = self.client.session
        sesion["carrito"] = {str(self.producto.id): 2}
        sesion.save()

        # Enviar los datos para confirmar el pedido.
        respuesta = self.client.post(
            reverse("confirmar_pedido"),
            {
                "direccion_entrega": "Calle 10 # 20-30",
                "metodo_pago": "CONTRAENTREGA",
                "notas": ""
            }
        )

        # Validar que se cree el pedido con sus detalles.
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(Pedido.objects.count(), 1)

        pedido = Pedido.objects.first()

        self.assertEqual(pedido.cliente, self.usuario)
        self.assertEqual(pedido.total, Decimal("170000.00"))
        self.assertEqual(pedido.detalles.count(), 1)
        self.assertEqual(pedido.detalles.first().cantidad, 2)

        # Consultar el inventario y validar el descuento.
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 8)

        # Validar que el carrito quede vacío.
        self.assertEqual(self.client.session["carrito"], {})

    def test_confirmar_pedido_con_carrito_vacio(self):
        # Intentar confirmar un pedido sin productos.
        respuesta = self.client.post(reverse("confirmar_pedido"))

        # Validar que no se cree ningún pedido.
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(Pedido.objects.count(), 0)

    def test_confirmar_pedido_requiere_autenticacion(self):
        # Cerrar la sesión del usuario.
        self.client.logout()

        # Intentar acceder a la confirmación del pedido.
        respuesta = self.client.get(reverse("confirmar_pedido"))

        # Validar que se solicite iniciar sesión.
        self.assertEqual(respuesta.status_code, 302)

    def test_cliente_no_puede_ver_pedido_de_otro_usuario(self):
        # Crear un pedido perteneciente a otro usuario.
        pedido = Pedido.objects.create(
            cliente=self.otro_usuario,
            direccion_entrega="Carrera 15 # 10-20",
            metodo_pago="CONTRAENTREGA",
            total=Decimal("25000.00")
        )

        # Intentar consultar el pedido ajeno.
        respuesta = self.client.get(
            reverse("detalle_pedido", args=[pedido.id])
        )

        # Validar que el acceso sea rechazado.
        self.assertEqual(respuesta.status_code, 404)
