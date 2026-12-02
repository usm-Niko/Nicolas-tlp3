from rest_framework import serializers

from .models import Experiencia


class ExperienciaPublicaSerializer(serializers.ModelSerializer):
    """Define exactamente qué información turística entrega nuestra API."""

    categorias = serializers.StringRelatedField(many=True)
    cupos_disponibles = serializers.IntegerField(read_only=True)

    class Meta:
        model = Experiencia
        fields = (
            "id",
            "nombre",
            "descripcion",
            "ubicacion",
            "latitud",
            "longitud",
            "imagen",
            "fecha",
            "duracion_minutos",
            "precio_por_persona",
            "capacidad_maxima",
            "cupos_disponibles",
            "categorias",
        )
