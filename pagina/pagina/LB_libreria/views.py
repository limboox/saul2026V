from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse

from backend.models import (
    Carrito,
    Categoria,
    Descuento,
    DetalleCarrito,
    DetallePedido,
    Marca,
    Pago,
    Pedido,
    Producto,
    Proveedor,
)
from limbo.models import Persona, Usuario


MODEL_COUNT_CONFIG = {
    "total_productos": Producto,
    "total_categorias": Categoria,
    "total_marcas": Marca,
    "total_proveedores": Proveedor,
    "total_pedidos": Pedido,
    "total_pagos": Pago,
    "total_carritos": Carrito,
    "total_detalle_carritos": DetalleCarrito,
    "total_personas": Persona,
    "total_usuarios_sistema": Usuario,
    "total_detalle_pedidos": DetallePedido,
}


def _resolve_username(identifier):
    user = User.objects.filter(email__iexact=identifier).first()
    return user.username if user else identifier


def _is_ajax_request(request):
    return request.headers.get("X-Requested-With") == "XMLHttpRequest"


def _dashboard_context():
    context = {
        "active_section": "dashboard",
        "page_kicker": "Centro de control",
        "page_heading": "Dashboard de la tienda y libreria",
        "page_copy": "Aqui tienes visibles las tablas principales de tu sistema de ventas: inventario, proveedores, carritos, pedidos, detalles y pagos, todo dentro del mismo dashboard.",
        "topbar_admin_url": "/admin/",
    }

    for key, model in MODEL_COUNT_CONFIG.items():
        context[key] = model.objects.count()

    context.update(
        {
            "pedidos_pendientes": Pedido.objects.filter(estado__iexact="pendiente").count(),
            "pagos_completados": Pago.objects.filter(estado__iexact="completado").count(),
            "descuentos_activos": Descuento.objects.filter(estado=True).count(),
            "productos_activos": Producto.objects.filter(estado=True).count(),
            "pedidos_recientes": Pedido.objects.select_related("persona").order_by("-fecha")[:6],
            "categorias_dashboard": Categoria.objects.order_by("nombre")[:6],
            "marcas_dashboard": Marca.objects.order_by("nombre")[:6],
            "proveedores_dashboard": Proveedor.objects.select_related("persona").order_by(
                "persona__apellido", "persona__nombre"
            )[:6],
            "descuentos_dashboard": Descuento.objects.order_by("-fecha_inicio")[:6],
            "carritos_dashboard": Carrito.objects.select_related("persona").order_by("-creado")[:6],
            "detalles_carrito_dashboard": DetalleCarrito.objects.select_related(
                "carrito", "carrito__persona", "producto"
            ).order_by("-carrito__creado")[:6],
            "pedidos_dashboard": Pedido.objects.select_related("persona").order_by("-fecha")[:6],
            "detalles_pedido_dashboard": DetallePedido.objects.select_related(
                "pedido", "pedido__persona", "producto"
            ).order_by("-pedido__fecha")[:6],
            "pagos_dashboard": Pago.objects.select_related("pedido", "pedido__persona").order_by("-fecha")[:6],
        }
    )
    return context


def home_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    return render(request, "index.html")


def validador(request):
    dashboard_url = reverse("dashboard")

    if request.user.is_authenticated:
        if _is_ajax_request(request):
            return JsonResponse({"success": True, "redirect_url": dashboard_url})
        return redirect("dashboard")

    if request.method != "POST":
        return redirect("login")

    identifier = request.POST.get("email", "").strip()
    password = request.POST.get("password", "")
    username = _resolve_username(identifier)
    user = authenticate(request, username=username, password=password)

    if user is None:
        error_message = "Credenciales incorrectas. Revisa tus datos e intenta de nuevo."
        if _is_ajax_request(request):
            return JsonResponse({"success": False, "error_message": error_message}, status=400)
        return render(request, "index.html", {"error_message": error_message})

    login(request, user)

    if not request.POST.get("remember"):
        request.session.set_expiry(0)

    if _is_ajax_request(request):
        return JsonResponse({"success": True, "redirect_url": dashboard_url})

    return redirect("dashboard")


@login_required
def dashboard_view(request):
    return render(request, "dashboard_complemento/dashboard.html", _dashboard_context())


def logout_view(request):
    logout(request)
    return redirect("login")
