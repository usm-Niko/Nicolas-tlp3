# Documentación de la API REST

Base local durante desarrollo:

```text
http://127.0.0.1:8000
```

La API es pública, no requiere autenticación y responde solamente JSON.

## Listar experiencias publicadas

```text
GET /api/experiencias/
```

Respuesta exitosa: `200 OK`.

## Filtrar por categoría

```text
GET /api/experiencias/?categoria=1
```

Parámetro opcional:

| Parámetro | Tipo | Descripción |
| --- | --- | --- |
| `categoria` | entero | Identificador de una categoría. |

## Consultar una experiencia publicada

```text
GET /api/experiencias/1/
```

Respuesta exitosa: `200 OK`.

Ejemplo de respuesta:

```json
{
  "id": 1,
  "nombre": "Tour Estadio Nacional",
  "descripcion": "Recorrido guiado por las tribunas.",
  "ubicacion": "Estadio Nacional, Ñuñoa, Santiago",
  "latitud": "-33.46408",
  "longitud": "-70.61001",
  "imagen": "",
  "fecha": "2026-12-04",
  "duracion_minutos": 90,
  "precio_por_persona": "12000.00",
  "capacidad_maxima": 25,
  "cupos_disponibles": 25,
  "categorias": ["Historia deportiva"]
}
```

## Restricciones

- La API muestra solo experiencias con `publicada=True`.
- Una experiencia inexistente o no publicada retorna `404 Not Found`.
- Solo está permitido `GET`.
- POST, PUT, PATCH, DELETE, HEAD y OPTIONS retornan `405 Method Not Allowed`.
- La API no expone reservas, usuarios, contraseñas ni datos personales.
