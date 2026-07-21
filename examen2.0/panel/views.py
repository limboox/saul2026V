from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CategoriaForm, ColeccionForm, FunkoForm, HeroMediaForm
from .models import Categoria, Coleccion, Funko, HeroMedia


def _active_hero_media():
    return HeroMedia.objects.filter(activo=True).order_by("-actualizado").first()


def _hero_media_is_video(hero_media):
    if not hero_media or not hero_media.archivo:
        return False

    extension = Path(hero_media.archivo.name).suffix.lower()
    return extension in {".mp4", ".webm", ".ogg", ".mov", ".m4v"}


def _hero_video_mime(hero_media):
    if not hero_media or not hero_media.archivo:
        return "video/mp4"

    extension = Path(hero_media.archivo.name).suffix.lower()
    return {
        ".mp4": "video/mp4",
        ".webm": "video/webm",
        ".ogg": "video/ogg",
        ".mov": "video/quicktime",
        ".m4v": "video/mp4",
    }.get(extension, "video/mp4")


def _media_url_for(path):
    relative_path = path.relative_to(settings.MEDIA_ROOT).as_posix()
    return f"{settings.MEDIA_URL}{relative_path}"


def _discover_video_url():
    if not settings.MEDIA_ROOT.exists():
        return None

    video_files = []
    for extension in (".mp4", ".webm", ".ogg", ".mov", ".m4v"):
        video_files.extend(settings.MEDIA_ROOT.rglob(f"*{extension}"))

    if not video_files:
        return None

    latest = max(video_files, key=lambda path: path.stat().st_mtime)
    return _media_url_for(latest)


def _hero_frame_context(hero_media):
    is_video = _hero_media_is_video(hero_media)
    discovered_video_url = _discover_video_url()

    if hero_media and hero_media.tipo == "frames" and not is_video:
        return {
            "hero_mode": "frames",
            "hero_frame_prefix": hero_media.frame_prefix,
            "hero_frame_total": hero_media.frame_total,
            "hero_frame_padding": hero_media.frame_padding,
            "hero_frame_extension": hero_media.frame_extension,
            "hero_is_video": False,
            "hero_video_mime": "video/mp4",
            "hero_video_url": None,
            "hero_frame_url": f"{settings.MEDIA_URL}{hero_media.frame_prefix}0001.{hero_media.frame_extension}",
        }

    return {
        "hero_mode": "video" if (is_video or discovered_video_url) else "frames",
        "hero_frame_prefix": "lego2_",
        "hero_frame_total": 105,
        "hero_frame_padding": 4,
        "hero_frame_extension": "jpg",
        "hero_is_video": bool(is_video or discovered_video_url),
        "hero_video_mime": _hero_video_mime(hero_media),
        "hero_video_url": hero_media.archivo.url if is_video and hero_media and hero_media.archivo else discovered_video_url,
        "hero_frame_url": f"{settings.MEDIA_URL}lego2_0001.jpg",
    }


def login_view(request):
    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST.get("username"),
            password=request.POST.get("password"),
        )
        if user is not None:
            login(request, user)
            return redirect("dashboard")
    return render(request, "login.html", {"page_title": "LEGO Technic | Acceso"})


@login_required
def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def dashboard(request):
    funkos = Funko.objects.select_related("categoria", "coleccion").order_by("-creado")
    low_stock = funkos.filter(stock__lte=5)[:5]
    total_valor = sum((item.precio * item.stock for item in funkos), Decimal("0"))
    hero_media = _active_hero_media()
    hero_config = _hero_frame_context(hero_media)

    contexto = {
        "page_title": "LEGO Technic | Panel administrativo",
        "brand_name": "LEGO Technic",
        "brand_tagline": "Control de catalogo, inventario y contenido 3D",
        "title": "Centro de control",
        "total_funkos": funkos.count(),
        "total_categorias": Categoria.objects.count(),
        "total_colecciones": Coleccion.objects.count(),
        "total_destacados": funkos.filter(destacado=True).count(),
        "total_valor": total_valor,
        "recientes": funkos[:5],
        "bajo_stock": low_stock,
        "hero_media": hero_media,
        **hero_config,
        "proximos": [
            "Subir video 3D promocional",
            "Conectar landing publica",
            "Activar seccion de lanzamientos",
        ],
    }
    return render(request, "dashboard.html", contexto)


@login_required
def configuracion(request):
    return render(request, "configuracion.html", {"page_title": "LEGO Technic | Configuracion"})


@login_required
def gestor_3d(request):
    current = _active_hero_media()
    hero_config = _hero_frame_context(current)
    form = HeroMediaForm(request.POST or None, request.FILES or None, instance=current)

    if request.method == "POST" and form.is_valid():
        media = form.save(commit=False)
        if media.activo:
            HeroMedia.objects.exclude(pk=media.pk).update(activo=False)
        media.save()
        return redirect("gestor_3d")

    return render(
        request,
        "gestor_3d.html",
        {
            "page_title": "LEGO Technic | Gestor 3D",
            "title": "Gestor 3D",
            "current_media": current,
            **hero_config,
            "form": form,
        },
    )


def vista_publica(request):
    hero_media = _active_hero_media()
    funkos = Funko.objects.select_related("categoria", "coleccion").filter(destacado=True).order_by("-creado")[:6]
    hero_config = _hero_frame_context(hero_media)
    return render(
        request,
        "publica.html",
        {
            "page_title": "LEGO Technic | Vista publica",
            "hero_media": hero_media,
            "destacados": funkos,
            **hero_config,
        },
    )


def _crud_context(title, subtitle, items, headers, create_url, edit_url, delete_url, empty_message, rows):
    return {
        "page_title": f"LEGO Technic | {title}",
        "title": title,
        "subtitle": subtitle,
        "items": items,
        "headers": headers,
        "create_url": create_url,
        "edit_url": edit_url,
        "delete_url": delete_url,
        "empty_message": empty_message,
        "rows": rows,
    }


@login_required
def categoria_list(request):
    items = Categoria.objects.all().order_by("nombre")
    rows = [{"item": item, "cells": [item.nombre, item.descripcion or "Sin descripcion"]} for item in items]
    return render(
        request,
        "crud/list.html",
        _crud_context(
            "Categorias",
            "Organiza el catalogo LEGO Technic por grupos claros y editables.",
            items,
            ["Nombre", "Descripcion"],
            "categoria_nueva",
            "categoria_editar",
            "categoria_eliminar",
            "Todavia no has creado categorias.",
            rows,
        ),
    )


@login_required
def categoria_nueva(request):
    form = CategoriaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("categoria")
    return render(request, "crud/form.html", {"title": "Nueva Categoria", "form": form, "back_url": "categoria", "page_title": "LEGO Technic | Nueva categoria"})


@login_required
def categoria_editar(request, pk):
    obj = get_object_or_404(Categoria, pk=pk)
    form = CategoriaForm(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("categoria")
    return render(request, "crud/form.html", {"title": "Editar Categoria", "form": form, "back_url": "categoria", "page_title": "LEGO Technic | Editar categoria"})


@login_required
def categoria_eliminar(request, pk):
    obj = get_object_or_404(Categoria, pk=pk)
    if request.method == "POST":
        obj.delete()
        return redirect("categoria")
    return render(request, "crud/delete.html", {"title": "Eliminar Categoria", "object": obj, "back_url": "categoria", "page_title": "LEGO Technic | Eliminar categoria"})


@login_required
def coleccion_list(request):
    items = Coleccion.objects.all().order_by("nombre")
    rows = [{"item": item, "cells": [item.nombre, "Activa" if item.activa else "Inactiva", item.descripcion or "Sin descripcion"]} for item in items]
    return render(
        request,
        "crud/list.html",
        _crud_context(
            "Colecciones",
            "Define colecciones temporales, lanzamientos o temporadas LEGO Technic.",
            items,
            ["Nombre", "Estado", "Descripcion"],
            "coleccion_nueva",
            "coleccion_editar",
            "coleccion_eliminar",
            "Todavia no has creado colecciones.",
            rows,
        ),
    )


@login_required
def coleccion_nueva(request):
    form = ColeccionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("coleccion")
    return render(request, "crud/form.html", {"title": "Nueva Coleccion", "form": form, "back_url": "coleccion", "page_title": "LEGO Technic | Nueva coleccion"})


@login_required
def coleccion_editar(request, pk):
    obj = get_object_or_404(Coleccion, pk=pk)
    form = ColeccionForm(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("coleccion")
    return render(request, "crud/form.html", {"title": "Editar Coleccion", "form": form, "back_url": "coleccion", "page_title": "LEGO Technic | Editar coleccion"})


@login_required
def coleccion_eliminar(request, pk):
    obj = get_object_or_404(Coleccion, pk=pk)
    if request.method == "POST":
        obj.delete()
        return redirect("coleccion")
    return render(request, "crud/delete.html", {"title": "Eliminar Coleccion", "object": obj, "back_url": "coleccion", "page_title": "LEGO Technic | Eliminar coleccion"})


@login_required
def funko_list(request):
    items = Funko.objects.select_related("categoria", "coleccion").all().order_by("nombre")
    rows = [
        {
            "item": item,
            "cells": [
                item.nombre,
                f"S/ {item.precio}",
                item.stock,
                item.categoria.nombre,
                item.coleccion.nombre,
                "Si" if item.destacado else "No",
            ],
        }
        for item in items
    ]
    return render(
        request,
        "crud/list.html",
        _crud_context(
            "Funkos",
            "Gestiona productos, precio, inventario y piezas destacadas de LEGO Technic.",
            items,
            ["Nombre", "Precio", "Stock", "Categoria", "Coleccion", "Destacado"],
            "funko_nuevo",
            "funko_editar",
            "funko_eliminar",
            "Todavia no has creado funkos.",
            rows,
        ),
    )


@login_required
def funko_nuevo(request):
    form = FunkoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("funko")
    return render(request, "crud/form.html", {"title": "Nuevo Set", "form": form, "back_url": "funko", "page_title": "LEGO Technic | Nuevo set"})


@login_required
def funko_editar(request, pk):
    obj = get_object_or_404(Funko, pk=pk)
    form = FunkoForm(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("funko")
    return render(request, "crud/form.html", {"title": "Editar Set", "form": form, "back_url": "funko", "page_title": "LEGO Technic | Editar set"})


@login_required
def funko_eliminar(request, pk):
    obj = get_object_or_404(Funko, pk=pk)
    if request.method == "POST":
        obj.delete()
        return redirect("funko")
    return render(request, "crud/delete.html", {"title": "Eliminar Set", "object": obj, "back_url": "funko", "page_title": "LEGO Technic | Eliminar set"})
