"""Funciones pequeñas para consultar servicios externos.

Mantener Open-Meteo aquí evita mezclar llamadas HTTP con las vistas HTML.
"""
from datetime import date

import requests


CODIGOS_CLIMA = {
    0: "Despejado",
    1: "Mayormente despejado",
    2: "Parcialmente nublado",
    3: "Nublado",
    45: "Neblina",
    48: "Neblina con escarcha",
    51: "Llovizna ligera",
    53: "Llovizna moderada",
    55: "Llovizna intensa",
    61: "Lluvia ligera",
    63: "Lluvia moderada",
    65: "Lluvia intensa",
    71: "Nieve ligera",
    73: "Nieve moderada",
    75: "Nieve intensa",
    80: "Chubascos ligeros",
    81: "Chubascos moderados",
    82: "Chubascos intensos",
    95: "Tormenta",
}


def obtener_pronostico(experiencia):
    """Devuelve clima para la fecha de una experiencia o None si no aplica.

    El enunciado pide solo experiencias de los próximos 14 días. Si Open-Meteo
    no responde, se devuelve None para que el sitio continúe funcionando.
    """
    dias_hasta_experiencia = (experiencia.fecha - date.today()).days
    if dias_hasta_experiencia < 0 or dias_hasta_experiencia > 14:
        return None

    parametros = {
        "latitude": experiencia.latitud,
        "longitude": experiencia.longitud,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min",
        "timezone": "America/Santiago",
        # Pedimos 15 días porque el día actual también cuenta en el pronóstico.
        "forecast_days": 15,
    }

    try:
        respuesta = requests.get("https://api.open-meteo.com/v1/forecast", params=parametros, timeout=5)
        respuesta.raise_for_status()
        diario = respuesta.json()["daily"]
        indice = diario["time"].index(experiencia.fecha.isoformat())
        codigo = diario["weather_code"][indice]

        return {
            "condicion": CODIGOS_CLIMA.get(codigo, "Condición no disponible"),
            "minima": diario["temperature_2m_min"][indice],
            "maxima": diario["temperature_2m_max"][indice],
        }
    except (requests.RequestException, KeyError, ValueError, TypeError):
        return None
