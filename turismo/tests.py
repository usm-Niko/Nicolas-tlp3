"""Pruebas pequeñas de las reglas más importantes del certamen."""
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Categoria, Experiencia, Reserva


class TurismoTests(TestCase):
    def setUp(self):
        self.categoria = Categoria.objects.create(nombre="Historia deportiva")
        self.experiencia = Experiencia.objects.create(
            nombre="Tour de prueba",
            descripcion="Experiencia para pruebas.",
            ubicacion="Santiago",
            latitud=Decimal("-33.45000"),
            longitud=Decimal("-70.66000"),
            fecha=timezone.localdate() + timedelta(days=3),
            duracion_minutos=90,
            precio_por_persona=Decimal("10000"),
            capacidad_maxima=5,
            publicada=True,
        )
        self.experiencia.categorias.add(self.categoria)
        self.oculta = Experiencia.objects.create(
            nombre="Experiencia no publicada",
            descripcion="No debe aparecer en la API.",
            ubicacion="Santiago",
            latitud=Decimal("-33.45000"),
            longitud=Decimal("-70.66000"),
            fecha=timezone.localdate() + timedelta(days=4),
            duracion_minutos=60,
            precio_por_persona=Decimal("8000"),
            capacidad_maxima=10,
            publicada=False,
        )
        self.usuario = User.objects.create_user(username="cliente", password="clave-prueba")

    def test_cancelar_reserva_libera_cupos(self):
        reserva = Reserva(
            cliente=self.usuario,
            experiencia=self.experiencia,
            cantidad_participantes=3,
            costo_total=Decimal("30000"),
        )
        reserva.full_clean()
        reserva.save()
        self.assertEqual(self.experiencia.cupos_disponibles, 2)

        reserva.estado = Reserva.Estado.CANCELADA
        reserva.save()
        self.assertEqual(self.experiencia.cupos_disponibles, 5)

    def test_no_permite_superar_cupos(self):
        Reserva.objects.create(
            cliente=self.usuario,
            experiencia=self.experiencia,
            cantidad_participantes=5,
            costo_total=Decimal("50000"),
        )
        otra_reserva = Reserva(
            cliente=User.objects.create_user(username="otro", password="clave-prueba"),
            experiencia=self.experiencia,
            cantidad_participantes=1,
            costo_total=Decimal("10000"),
        )
        with self.assertRaises(ValidationError):
            otra_reserva.full_clean()

    def test_api_solo_expone_publicadas_y_filtra_categoria(self):
        respuesta = self.client.get(reverse("turismo:api_experiencias"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(len(respuesta.json()), 1)
        self.assertEqual(respuesta.json()[0]["nombre"], "Tour de prueba")

        respuesta = self.client.get(
            reverse("turismo:api_experiencias"), {"categoria": self.categoria.id}
        )
        self.assertEqual(len(respuesta.json()), 1)

    def test_api_oculta_no_publicadas_y_rechaza_otros_metodos(self):
        detalle_oculto = reverse("turismo:api_experiencia_detalle", args=[self.oculta.id])
        self.assertEqual(self.client.get(detalle_oculto).status_code, 404)

        url = reverse("turismo:api_experiencias")
        for metodo in ("post", "put", "patch", "delete", "head", "options"):
            respuesta = getattr(self.client, metodo)(url)
            self.assertEqual(respuesta.status_code, 405, f"{metodo} debería retornar 405")
