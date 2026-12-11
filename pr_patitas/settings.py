
# Importar las herramientas necesarias.
import os
import sys
from pathlib import Path

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

# Calcular la ruta principal del proyecto.
BASE_DIR = Path(__file__).resolve().parent.parent

# Configurar la clave secreta.
SECRET_KEY = os.getenv(
    'SECRET_KEY',
    'django-insecure-clave-solo-para-desarrollo-local'
)

# Configurar el modo de ejecución.
DEBUG = os.getenv('DEBUG', 'True').lower() in ('true', '1', 'yes')

# Identificar si Django está ejecutando pruebas.
EN_PRUEBAS = 'test' in sys.argv

# Validar la clave secreta en producción.
if not DEBUG and not EN_PRUEBAS:
    if (
        not os.getenv('SECRET_KEY')
        or SECRET_KEY.startswith('django-insecure-')
        or len(SECRET_KEY) < 50
    ):
        raise ImproperlyConfigured(
            'Configura una SECRET_KEY segura para producción.'
        )

# Configurar los dominios permitidos.
ALLOWED_HOSTS = ['127.0.0.1', 'localhost']

dominios = os.getenv('ALLOWED_HOSTS', '')
if dominios:
    ALLOWED_HOSTS += [
        dominio.strip()
        for dominio in dominios.split(',')
        if dominio.strip()
    ]

render_hostname = os.getenv('RENDER_EXTERNAL_HOSTNAME')
if render_hostname:
    ALLOWED_HOSTS.append(render_hostname)

# Configurar los orígenes permitidos para formularios.
CSRF_TRUSTED_ORIGINS = []

if render_hostname:
    CSRF_TRUSTED_ORIGINS.append(f'https://{render_hostname}')

origenes = os.getenv('CSRF_TRUSTED_ORIGINS', '')
if origenes:
    CSRF_TRUSTED_ORIGINS += [
        origen.strip()
        for origen in origenes.split(',')
        if origen.strip()
    ]

# Configurar la conexión segura detrás del proxy de Render.
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Activar medidas de seguridad fuera de las pruebas.
SESSION_COOKIE_SECURE = not DEBUG and not EN_PRUEBAS
CSRF_COOKIE_SECURE = not DEBUG and not EN_PRUEBAS
SECURE_SSL_REDIRECT = not DEBUG and not EN_PRUEBAS

# Configurar HSTS únicamente en producción.
SECURE_HSTS_SECONDS = 31536000 if not DEBUG and not EN_PRUEBAS else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False

# Registrar las aplicaciones del proyecto.
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'app_usuarios.apps.AppUsuariosConfig',
    'app_catalogo.apps.AppCatalogoConfig',
    'app_pedidos.apps.AppPedidosConfig',
    'app_agenda.apps.AppAgendaConfig',
]

# Configurar los procesos que se ejecutan antes y después de cada solicitud.
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# Configurar las rutas principales.
ROOT_URLCONF = 'pr_patitas.urls'

# Configurar las plantillas HTML.
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# Configurar la aplicación WSGI.
WSGI_APPLICATION = 'pr_patitas.wsgi.application'

# Configurar SQLite local o PostgreSQL en producción.
DATABASES = {
    'default': dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=300,
        conn_health_checks=True,
    )
}

# Configurar las validaciones de contraseñas.
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Configurar el idioma y la zona horaria.
LANGUAGE_CODE = 'es-co'
TIME_ZONE = 'America/Bogota'
USE_I18N = True
USE_TZ = True

# Configurar los archivos estáticos.
STATIC_URL = '/static/'
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Configurar el almacenamiento de archivos estáticos en producción.
if not DEBUG:
    STORAGES = {
        'default': {
            'BACKEND': 'django.core.files.storage.FileSystemStorage',
        },
        'staticfiles': {
            'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
        },
    }

# Configurar los archivos multimedia.
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Configurar los modelos y el inicio de sesión.
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'inicio'
