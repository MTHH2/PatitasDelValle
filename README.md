# Patitas del Valle
### Tienda y agenda de servicios para mascotas

Proyecto integrador desarrollado con Django para el programa **Análisis y Desarrollo de Software (ADSO) – SENA**.

## 1. Descripción

Patitas del Valle es una aplicación web que permite gestionar una tienda de productos para mascotas y ofrecer servicios mediante un sistema de reservas.

## 2. Funcionalidades

**Clientes**
- Registro e inicio de sesión.
- Gestión del perfil y registro de mascotas.
- Consulta, búsqueda y filtrado de productos.
- Carrito de compras y realización de pedidos.
- Historial y consulta de pedidos.
- Reserva y cancelación de citas.

**Administradores**
- Gestión de categorías, productos y servicios.
- Control de precios e inventario.
- Alertas de existencias bajas.
- Administración de pedidos y citas.
- Carga de datos de ejemplo.

## 3. Tecnologías

| Tecnología | Uso |
|---|---|
| Python 3.14 | Lenguaje de programación |
| Django 5.2 | Framework web |
| SQLite | Base de datos |
| HTML5 | Estructura |
| CSS3 | Diseño |
| Bootstrap | Componentes y estilos |
| Pillow | Gestión de imágenes |

## 4. Instalación y ejecución

Clonar el repositorio:

```bash
git clone https://github.com/MTHH2/PatitasDelValle.git
cd PatitasDelValle
```

Crear y activar el entorno virtual:

```bash
python -m venv venv
venv\Scripts\activate
```

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

Crear las tablas de la base de datos:

```bash
python manage.py migrate
```

Crear el usuario administrador:

```bash
python manage.py createsuperuser
```

Iniciar el servidor:

```bash
python manage.py runserver
```

Abrir en el navegador: `http://127.0.0.1:8000/`

## 5. Datos de ejemplo

Para cargar los datos iniciales:

1. Iniciar sesión con el usuario administrador.
2. Ingresar al panel `/admin/`.
3. Seleccionar **Cargar datos de ejemplo**.
4. Confirmar la operación.

Se crearán categorías, productos y servicios de prueba sin duplicar los registros existentes.

## 6. Pruebas

Para ejecutar las pruebas automatizadas:

```bash
python manage.py test
```

**Resultado:** 33 pruebas aprobadas.

## 7. Estructura del proyecto

| Aplicación | Descripción |
|---|---|
| `app_usuarios` | Usuarios, perfiles y mascotas |
| `app_catalogo` | Categorías, productos y servicios |
| `app_pedidos` | Carrito y pedidos |
| `app_agenda` | Reservas y citas |
| `pr_patitas` | Configuración principal de Django |

Directorios adicionales:

- `templates/`: plantillas HTML.
- `static/`: archivos CSS e imágenes estáticas.
- `media/`: imágenes de productos y servicios.

## 8. Autor

**Aprendiz:** [Marian Portela Olaya]  
**Ficha:** [3232516]  
**Programa:** Análisis y Desarrollo de Software (ADSO)  
**Institución:** SENA


**Patitas del Valle – Cali, Colombia**
