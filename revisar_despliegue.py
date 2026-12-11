
import csv
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
resultados = []


def verificar(nombre, condicion, detalle):
    estado = 'OK' if condicion else 'FALTA'
    resultados.append([nombre, estado, detalle])


def ejecutar(comando):
    resultado = subprocess.run(
        comando,
        cwd=BASE_DIR,
        capture_output=True,
        text=True,
        shell=False
    )
    return resultado.returncode == 0, resultado.stdout + resultado.stderr


# Consultar los archivos principales.
requirements = BASE_DIR / 'requirements.txt'
settings = BASE_DIR / 'pr_patitas' / 'settings.py'
build = BASE_DIR / 'build.sh'
version = BASE_DIR / '.python-version'
atributos = BASE_DIR / '.gitattributes'
gitignore = BASE_DIR / '.gitignore'

texto_requirements = requirements.read_text(encoding='utf-8-sig') if requirements.exists() else ''
texto_settings = settings.read_text(encoding='utf-8-sig') if settings.exists() else ''
texto_build = build.read_text(encoding='utf-8-sig') if build.exists() else ''
texto_version = version.read_text(encoding='utf-8-sig').strip() if version.exists() else ''
texto_atributos = atributos.read_text(encoding='utf-8-sig') if atributos.exists() else ''
texto_gitignore = gitignore.read_text(encoding='utf-8-sig') if gitignore.exists() else ''

# Verificar la versión de Python.
verificar(
    'Versión de Python',
    sys.version.split()[0] == texto_version,
    f'Python instalado: {sys.version.split()[0]}; configurado: {texto_version}'
)

# Verificar las dependencias.
verificar(
    'Archivo requirements.txt',
    requirements.exists(),
    'Archivo de dependencias'
)

for paquete in [
    'Django==',
    'gunicorn==',
    'dj-database-url==',
    'psycopg==',
    'whitenoise==',
    'pillow=='
]:
    verificar(
        f'Dependencia {paquete.rstrip("=")}',
        paquete.lower() in texto_requirements.lower(),
        'Dependencia registrada en requirements.txt'
    )

# Verificar el script de construcción.
verificar(
    'Archivo build.sh',
    build.exists(),
    'Script de construcción'
)

for instruccion in [
    'pip install -r requirements.txt',
    'python manage.py collectstatic --no-input',
    'python manage.py migrate',
    'python manage.py createsuperuser --no-input'
]:
    verificar(
        f'Instrucción build.sh: {instruccion.split()[0]}',
        instruccion in texto_build,
        'Instrucción de despliegue'
    )

# Verificar los archivos de configuración.
verificar(
    'Archivo .python-version',
    version.exists(),
    'Versión de Python para Render'
)

verificar(
    'Archivo .gitattributes',
    atributos.exists(),
    'Configuración de finales de línea'
)

verificar(
    'Finales de línea LF',
    '*.sh text eol=lf' in texto_atributos,
    'Archivos shell configurados con LF'
)

# Verificar las exclusiones de Git.
verificar(
    'Archivo .gitignore',
    gitignore.exists(),
    'Exclusiones del repositorio'
)

for elemento in ['venv/', '.env', '*.sqlite3', 'staticfiles/', 'media/']:
    verificar(
        f'Git ignora {elemento}',
        elemento in texto_gitignore,
        'Regla encontrada en .gitignore'
    )

# Verificar la configuración de Django.
for nombre, texto, condicion in [
    ('DEBUG por variable de entorno', texto_settings, "os.getenv('DEBUG'"),
    ('SECRET_KEY por variable de entorno', texto_settings, "os.getenv('SECRET_KEY'"),
    ('Base de datos PostgreSQL', texto_settings, 'dj_database_url.config('),
    ('Middleware WhiteNoise', texto_settings, 'whitenoise.middleware.WhiteNoiseMiddleware'),
    ('Directorio STATIC_ROOT', texto_settings, 'STATIC_ROOT'),
    ('Dominios permitidos', texto_settings, 'ALLOWED_HOSTS'),
    ('Orígenes CSRF', texto_settings, 'CSRF_TRUSTED_ORIGINS'),
    ('Proxy HTTPS', texto_settings, 'SECURE_PROXY_SSL_HEADER'),
    ('Cookies seguras', texto_settings, 'SESSION_COOKIE_SECURE'),
    ('Protección HSTS', texto_settings, 'SECURE_HSTS_SECONDS')
]:
    verificar(
        nombre,
        condicion in texto,
        'Configuración encontrada en settings.py'
    )

# Comprobar que no haya archivos sensibles versionados.
correcto, salida = ejecutar(['git', 'ls-files'])
archivos_versionados = salida.splitlines() if correcto else []

sensibles = [
    archivo for archivo in archivos_versionados
    if archivo == '.env'
    or archivo == 'db.sqlite3'
    or archivo.startswith('venv/')
]

verificar(
    'Archivos sensibles fuera de Git',
    correcto and not sensibles,
    'No se encontraron archivos sensibles versionados'
    if correcto and not sensibles
    else ', '.join(sensibles)
    if sensibles
    else 'No se pudo consultar Git'
)

# Ejecutar comprobaciones de Django.
for nombre, comando in [
    ('Django check', [sys.executable, 'manage.py', 'check']),
    (
        'Migraciones verificadas',
        [sys.executable, 'manage.py', 'makemigrations', '--check', '--dry-run']
    ),
    ('Pruebas automatizadas', [sys.executable, 'manage.py', 'test'])
]:
    correcto, salida = ejecutar(comando)

    detalle = (
        salida.strip().splitlines()[-1]
        if salida.strip()
        else 'Sin salida'
    )

    verificar(nombre, correcto, detalle)

# Generar el informe.
archivo_csv = BASE_DIR / 'revision_despliegue.csv'

with archivo_csv.open('w', newline='', encoding='utf-8-sig') as archivo:
    escritor = csv.writer(archivo)
    escritor.writerow(['Verificacion', 'Estado', 'Detalle'])
    escritor.writerows(resultados)

# Mostrar el resumen.
aprobadas = sum(
    1 for resultado in resultados
    if resultado[1] == 'OK'
)

faltantes = len(resultados) - aprobadas

print(f'\nRevisiones realizadas: {len(resultados)}')
print(f'Aprobadas: {aprobadas}')
print(f'Pendientes: {faltantes}')
print(f'Informe generado: {archivo_csv.name}')

if faltantes:
    print('\nVerificaciones pendientes:')

    for resultado in resultados:
        if resultado[1] == 'FALTA':
            print(f'- {resultado[0]}: {resultado[2]}')
