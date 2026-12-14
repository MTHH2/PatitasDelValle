
import json
import os
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"


def enviar_correo(destinatario, asunto, contenido_html, nombre_destinatario=None, contenido_texto=None):
    api_key = os.getenv("BREVO_API_KEY")
    correo_remitente = os.getenv("BREVO_SENDER_EMAIL")
    nombre_remitente = os.getenv("BREVO_SENDER_NAME", "Patitas del Valle")

    if not api_key:
        raise ValueError("Falta configurar BREVO_API_KEY.")

    if not correo_remitente:
        raise ValueError("Falta configurar BREVO_SENDER_EMAIL.")

    datos = {
        "sender": {
            "name": nombre_remitente,
            "email": correo_remitente
        },
        "to": [
            {
                "email": destinatario,
                **({"name": nombre_destinatario} if nombre_destinatario else {})
            }
        ],
        "subject": asunto,
        "htmlContent": contenido_html
    }

    if contenido_texto:
        datos["textContent"] = contenido_texto

    solicitud = Request(
        BREVO_API_URL,
        data=json.dumps(datos).encode("utf-8"),
        headers={
            "accept": "application/json",
            "api-key": api_key,
            "content-type": "application/json"
        },
        method="POST"
    )

    try:
        with urlopen(solicitud, timeout=20) as respuesta:
            resultado = respuesta.read().decode("utf-8")
            return json.loads(resultado) if resultado else {}

    except HTTPError as error:
        detalle = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Brevo rechazó el envío. Código HTTP: {error.code}. Detalle: {detalle}"
        ) from error

    except URLError as error:
        raise RuntimeError(
            f"No fue posible conectar con Brevo: {error.reason}"
        ) from error
