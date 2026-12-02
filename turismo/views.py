"""Vistas HTML: inicio, catálogo, detalle y reservas."""
from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import views as auth_views
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ReservaForm
from .models import Categoria, Experiencia, Reserva
from .services import obtener_pronostico


def agregar_pronosticos(experiencias):
    """Agrega un atributo temporal a cada experiencia para usarlo en HTML."""
    for experiencia in experiencias:
        experiencia.pronostico = obtener_pronostico(experiencia)
    return experiencias


def inicio(request):
    """Muestra una selección de próximas experiencias publicadas."""
    experiencias = list(
        Experiencia.objects.filter(publicada=True, fecha__gte=date.today())
        .prefetch_related("categorias")[:3]
    )
    agregar_pronosticos(experiencias)
    return render(request, "turismo/inicio.html", {"experiencias": experiencias})


def catalogo(request):
    """Catálogo público con filtros por texto, categoría, ubicación y fecha."""
    experiencias = Experiencia.objects.filter(publicada=True).prefetch_related("categorias")
    categorias = Categoria.objects.all()

    texto = request.GET.get("q", "").strip()
    categoria_id = request.GET.get("categoria", "")
    ubicacion = request.GET.get("ubicacion", "").strip()
    fecha = request.GET.get("fecha", "")

    if texto:
        experiencias = experiencias.filter(nombre__icontains=texto)
    if categoria_id:
        experiencias = experiencias.filter(categorias__id=categoria_id)
    if ubicacion:
        experiencias = experiencias.filter(ubicacion__icontains=ubicacion)
    if fecha:
        experiencias = experiencias.filter(fecha=fecha)

    experiencias = list(experiencias.distinct())
    agregar_pronosticos(experiencias)

    contexto = {
        "experiencias": experiencias,
        "categorias": categorias,
        "texto": texto,
        "categoria_id": categoria_id,
        "ubicacion": ubicacion,
        "fecha": fecha,
    }
    return render(request, "turismo/catalogo.html", contexto)


def detalle_experiencia(request, experiencia_id):
    """Detalle público de una experiencia publicada."""
    experiencia = get_object_or_404(
        Experiencia.objects.filter(publicada=True).prefetch_related("categorias"),
        pk=experiencia_id,
    )
    experiencia.pronostico = obtener_pronostico(experiencia)
    return render(request, "turismo/detalle_experiencia.html", {"experiencia": experiencia})


@login_required
def reservar(request, experiencia_id):
    """Crea una reserva; Reserva.clean() aplica las reglas en el servidor."""
    experiencia = get_object_or_404(Experiencia, pk=experiencia_id, publicada=True)

    if request.method == "POST":
        formulario = ReservaForm(request.POST)
        if formulario.is_valid():
            reserva = formulario.save(commit=False)
            reserva.cliente = request.user
            reserva.experiencia = experiencia
            # Se calcula antes de validar porque costo_total no aparece en el formulario.
            reserva.costo_total = experiencia.precio_por_persona * reserva.cantidad_participantes
            try:
                # Ejecuta las reglas con el usuario y experiencia ya asignados.
                reserva.full_clean()
            except ValidationError as error:
                for campo, errores in error.message_dict.items():
                    formulario.add_error(campo if campo in formulario.fields else None, errores)
            else:
                reserva.save()
                messages.success(request, "Reserva creada correctamente.")
                return redirect("turismo:mis_reservas")
    else:
        formulario = ReservaForm()

    return render(
        request,
        "turismo/reservar.html",
        {"experiencia": experiencia, "formulario": formulario},
    )


@login_required
def mis_reservas(request):
    reservas = Reserva.objects.filter(cliente=request.user).select_related("experiencia")
    return render(request, "turismo/mis_reservas.html", {"reservas": reservas})


@login_required
@require_POST
def cancelar_reserva(request, reserva_id):
    """Solo el dueño puede cancelar. Al cambiar el estado, libera cupos."""
    reserva = get_object_or_404(Reserva, pk=reserva_id, cliente=request.user)
    if reserva.estado == Reserva.Estado.ACTIVA:
        reserva.estado = Reserva.Estado.CANCELADA
        reserva.save()
        messages.success(request, "Reserva cancelada. Los cupos fueron liberados.")
    return redirect("turismo:mis_reservas")


def iniciar_sesion(request):
    return auth_views.LoginView.as_view(template_name="turismo/login.html")(request)
