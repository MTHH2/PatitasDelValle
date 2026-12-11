# Importar os para leer las variables de entorno de Windows.
import os  # Permitir acceder a la clave secreta del sistema.
# Importar Path para manejar las rutas de las carpetas del proyecto.
from pathlib import Path  # Permite trabajar con las ubicaciones de los archivos.

# Calcular la ruta principal donde se encuentra el proyecto.
BASE_DIR = Path(__file__).resolve().parent.parent  # Obtener la carpeta principal de PatitasDelValle.

# Conservar la clave secreta original generada por Django.
SECRET_KEY = os.getenv('SECRET_KEY')

# Activar el modo de desarrollo para mostrar errores durante la programación.
DEBUG = True  # Permitir que Django muestre información de errores mientras desarrollamos.

# Configurar los dominios y direcciones IP que pueden acceder al proyecto.
ALLOWED_HOSTS = ['127.0.0.1', 'localhost'] 

# Registrar las aplicaciones que utilizará el proyecto.
INSTALLED_APPS = [
    'django.contrib.admin',  # Habilitar el panel de administración de Django.
    'django.contrib.auth',  # Habilitar el sistema de usuarios y autenticación.
    'django.contrib.contenttypes',  # Permitir que Django administre los tipos de modelos.
    'django.contrib.sessions',  # Habilitar el manejo de sesiones de los usuarios.
    'django.contrib.messages',  # Permitir mostrar mensajes dentro de las páginas.
    'django.contrib.staticfiles',  # Habilitar el manejo de archivos estáticos.
    'app_usuarios.apps.AppUsuariosConfig',  # Registrar la aplicación de usuarios y mascotas.
    'app_catalogo.apps.AppCatalogoConfig',  # Registrar la aplicación de productos y servicios.
    'app_pedidos.apps.AppPedidosConfig',  # Registrar la aplicación de pedidos y carrito.
    'app_agenda.apps.AppAgendaConfig',  # Registrar la aplicación de citas.
]

# Configurar los procesos que se ejecutan antes y después de atender una solicitud.
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',  # Aplicar medidas básicas de seguridad.
    'django.contrib.sessions.middleware.SessionMiddleware',  # Administrar las sesiones de los usuarios.
    'django.middleware.common.CommonMiddleware',  # Aplicar configuraciones generales de las solicitudes.
    'django.middleware.csrf.CsrfViewMiddleware',  # Proteger los formularios contra ataques CSRF.
    'django.contrib.auth.middleware.AuthenticationMiddleware',  # Identificar al usuario que inició sesión.
    'django.contrib.messages.middleware.MessageMiddleware',  # Administrar los mensajes temporales.
    'django.middleware.clickjacking.XFrameOptionsMiddleware',  # Proteger las páginas contra clickjacking.
]

# Indicar dónde se encuentra el archivo principal de las rutas.
ROOT_URLCONF = 'pr_patitas.urls'  # Utilizar las rutas definidas en pr_patitas/urls.py.

# Configurar plantillas HTML.
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',  # Utilizar el motor de plantillas de Django.
        'DIRS': [BASE_DIR / 'templates'],  # Buscar las plantillas HTML en la carpeta general templates.
        'APP_DIRS': True,  # Permitir que Django busque plantillas dentro de las aplicaciones.
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',  # Enviar información de la solicitud a las plantillas.
                'django.contrib.auth.context_processors.auth',  # Permitir consultar los datos del usuario.
                'django.contrib.messages.context_processors.messages',  # Permitir mostrar mensajes en las plantillas.
            ],
        },
    },
]

# Indicar el archivo que utilizará Django para ejecutar el proyecto mediante WSGI.
WSGI_APPLICATION = 'pr_patitas.wsgi.application'  # Conectar el proyecto con su configuración WSGI.

# Configurar la base de datos que se utilizará 
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',  # Utilizar SQLite durante el desarrollo local.
        'NAME': BASE_DIR / 'db.sqlite3',  
    }
}

# Configurar las validaciones que se aplicarán a las contraseñas.
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',  # Evitar contraseñas parecidas a los datos del usuario.
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',  # Exigir una longitud mínima para las contraseñas.
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',  # Evitar contraseñas demasiado comunes.
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',  # Evitar contraseñas compuestas únicamente por números.
    },
]

# Configurar el idioma principal del proyecto.
LANGUAGE_CODE = 'es-co'  # Mostrar los textos de Django en español de Colombia.

# Configurar la zona horaria utilizada para las fechas y horas.
TIME_ZONE = 'America/Bogota'  

# Activar el sistema de traducciones de Django.
USE_I18N = True  # Permitir que el proyecto utilice traducciones.

# Activar el manejo de fechas con zonas horarias.
USE_TZ = True  # Permitir que Django administre correctamente las fechas y horas.

# Definir la dirección desde donde se cargarán los archivos estáticos.
STATIC_URL = '/static/'  # Utilizar esta dirección para cargar CSS, JavaScript e imágenes estáticas.

# Indicar la carpeta donde estarán los archivos estáticos del proyecto.
STATICFILES_DIRS = [
    BASE_DIR / 'static',  # Buscar los archivos estáticos en la carpeta general static.
]

# Definir la carpeta donde Django reunirá los archivos estáticos para el despliegue.
STATIC_ROOT = BASE_DIR / 'staticfiles'  # Guardar aquí los archivos preparados para producción.

# Definir la dirección utilizada para acceder a las imágenes y archivos subidos.
MEDIA_URL = '/media/'  # Utilizar esta dirección para mostrar archivos multimedia.

# Definir la carpeta donde se guardarán las imágenes y archivos que suban los usuarios.
MEDIA_ROOT = BASE_DIR / 'media'  # Guardar los archivos subidos dentro de la carpeta media.

# Configurar el tipo de identificador que tendrán los modelos.
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'  # Utilizar identificadores numéricos grandes automáticamente.
# Definir la dirección de inicio de sesión.
LOGIN_URL = 'login'

# Definir la página a la que se redirige después de iniciar sesión.
LOGIN_REDIRECT_URL = 'inicio'