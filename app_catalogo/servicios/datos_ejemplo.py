
from decimal import Decimal

from django.db import transaction

from app_catalogo.models import Categoria, Producto, Servicio


@transaction.atomic
def cargar_datos_ejemplo():
    # Crear las categorías de productos.
    categorias = [
        ("Alimentos", "Alimentos para mascotas."),
        ("Accesorios", "Accesorios para perros y gatos."),
        ("Higiene", "Productos para el cuidado de mascotas."),
    ]

    categorias_creadas = {}

    for nombre, descripcion in categorias:
        categoria, creada = Categoria.objects.get_or_create(
            nombre=nombre,
            defaults={"descripcion": descripcion}
        )
        categorias_creadas[nombre] = categoria

    # Crear los productos de ejemplo.
    productos = [
        {
            "nombre": "Concentrado para perro PetCool",
            "descripcion": "Alimento para perros.",
            "precio": Decimal("85000.00"),
            "stock": 20,
            "categoria": "Alimentos",
        },
        {
            "nombre": "Collar ajustable color azul",
            "descripcion": "Collar ajustable para perros.",
            "precio": Decimal("25000.00"),
            "stock": 15,
            "categoria": "Accesorios",
        },
        {
            "nombre": "Shampoo para mascotas Anti Pulgas",
            "descripcion": "Shampoo para la higiene de mascotas.",
            "precio": Decimal("18000.00"),
            "stock": 10,
            "categoria": "Higiene",
        },
        {
            "nombre": "Correa para paseo",
            "descripcion": "Correa resistente para perros.",
            "precio": Decimal("30000.00"),
            "stock": 12,
            "categoria": "Accesorios",
        },
        {
            "nombre": "Galletas para perros",
            "descripcion": "Premios para perros.",
            "precio": Decimal("12000.00"),
            "stock": 25,
            "categoria": "Alimentos",
        },
    ]

    productos_creados = 0

    for datos in productos:
        categoria = categorias_creadas[datos.pop("categoria")]

        producto, creado = Producto.objects.get_or_create(
            nombre=datos["nombre"],
            defaults={
                **datos,
                "categoria": categoria,
                "disponible": True,
            }
        )

        if creado:
            productos_creados += 1

    # Crear los servicios de ejemplo.
    servicios = [
        {
            "nombre": "Baño y peluquería",
            "tipo": "PELUQUERIA",
            "descripcion": "Baño y cuidado del pelaje.",
            "precio": Decimal("40000.00"),
            "duracion_minutos": 60,
        },
        {
            "nombre": "Consulta veterinaria",
            "tipo": "VETERINARIA",
            "descripcion": "Revisión general de la mascota.",
            "precio": Decimal("60000.00"),
            "duracion_minutos": 60,
        },
        {
            "nombre": "Paseo canino",
            "tipo": "PASEO",
            "descripcion": "Servicio de paseo para perros.",
            "precio": Decimal("20000.00"),
            "duracion_minutos": 60,
        },
    ]

    servicios_creados = 0

    for datos in servicios:
        servicio, creado = Servicio.objects.get_or_create(
            nombre=datos["nombre"],
            defaults={
                **datos,
                "activo": True,
            }
        )

        if creado:
            servicios_creados += 1

    return {
        "categorias": len(categorias_creadas),
        "productos": productos_creados,
        "servicios": servicios_creados,
    }
