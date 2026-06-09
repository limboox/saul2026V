from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CategoriaForm, DescuentoForm, MarcaForm, PagoForm, PedidoForm, ProductoForm, ProveedorForm
from limbo.models import Persona, Usuario

from .models import Carrito, Categoria, Descuento, Marca, Pago, Pedido, Producto, Proveedor


BASE_COUNT_MODELS = {
    "total_productos": Producto,
    "total_pedidos": Pedido,
    "total_pagos": Pago,
    "total_categorias": Categoria,
    "total_marcas": Marca,
    "total_proveedores": Proveedor,
    "total_personas": Persona,
    "total_usuarios_sistema": Usuario,
    "total_carritos": Carrito,
}


PAGE_META = {
    "prestamos": {
        "page_kicker": "Operacion comercial",
        "page_heading": "Movimientos de preventa y venta",
        "page_copy": "Aqui puedes revisar pedidos, carritos y pagos recientes para entender el flujo comercial del sistema.",
        "topbar_admin_url": "/admin/",
    },
    "catalogo": {
        "page_kicker": "Modulo maestro",
        "page_heading": "Catalogo del sistema",
        "page_copy": "Este modulo esta conectado directamente con Producto, Categoria, Marca y Proveedor, que son las entidades principales de tu inventario.",
        "topbar_admin_url": "/admin/",
    },
    "reportes": {
        "page_kicker": "Analitica operativa",
        "page_heading": "Reportes del sistema",
        "page_copy": "Estos indicadores salen de tus modelos actuales y te ayudan a explicar el comportamiento general del proyecto sin inventar tablas nuevas.",
        "topbar_admin_url": "/admin/",
    },
    "configuracion": {
        "page_kicker": "Parametros base",
        "page_heading": "Configuracion general",
        "page_copy": "Aqui tienes acceso rapido a descuentos, categorias, marcas y proveedores para mantener el sistema preparado.",
        "topbar_admin_url": "/admin/",
    },
    "carrito": {
        "page_kicker": "Gestion de carrito",
        "page_heading": "Carritos de compra",
        "page_copy": "Aqui puedes consultar los carritos activos de tus clientes y revisar los detalles de compra.",
        "topbar_back_url": "/backend/prestamos/",
        "topbar_back_label": "Volver a prestamos",
        "topbar_admin_url": "/admin/backend/carrito/",
    },
    "categoria": {
        "page_kicker": "CRUD de categoria",
        "page_heading": "Gestion de categorias",
        "page_copy": "Aqui puedes registrar, editar y eliminar categorias desde una sola pantalla, manteniendo la misma estructura general del sistema.",
        "topbar_back_url": "/backend/catalogo/",
        "topbar_back_label": "Volver al catalogo",
        "topbar_admin_url": "/admin/backend/categoria/",
    },
    "descuento": {
        "page_kicker": "CRUD de descuento",
        "page_heading": "Gestion de descuentos",
        "page_copy": "Aqui puedes administrar promociones, porcentajes y vigencias para apoyar la venta de tu tienda o libreria.",
        "topbar_back_url": "/backend/reportes/",
        "topbar_back_label": "Volver a reportes",
        "topbar_admin_url": "/admin/backend/descuento/",
    },
    "marca": {
        "page_kicker": "CRUD de marca",
        "page_heading": "Gestion de marcas",
        "page_copy": "Aqui puedes registrar, editar y eliminar marcas para organizar mejor tus productos.",
        "topbar_back_url": "/backend/catalogo/",
        "topbar_back_label": "Volver al catalogo",
        "topbar_admin_url": "/admin/backend/marca/",
    },
    "proveedor": {
        "page_kicker": "CRUD de proveedor",
        "page_heading": "Gestion de proveedores",
        "page_copy": "Aqui puedes vincular personas con proveedores y mantener ordenada la red de abastecimiento de la tienda.",
        "topbar_back_url": "/backend/catalogo/",
        "topbar_back_label": "Volver al catalogo",
        "topbar_admin_url": "/admin/backend/proveedor/",
    },
    "producto": {
        "page_kicker": "CRUD de producto",
        "page_heading": "Gestion de productos",
        "page_copy": "Aqui puedes registrar, editar y eliminar productos con categoria, marca, proveedor y descuentos asociados.",
        "topbar_back_url": "/backend/catalogo/",
        "topbar_back_label": "Volver al catalogo",
        "topbar_admin_url": "/admin/backend/producto/",
    },
    "pedido": {
        "page_kicker": "CRUD de pedido",
        "page_heading": "Gestion de pedidos",
        "page_copy": "Aqui puedes registrar, editar y eliminar pedidos vinculados a personas, controlando montos, estado y pago dentro del mismo modulo.",
        "topbar_back_url": "/backend/prestamos/",
        "topbar_back_label": "Volver a prestamos",
        "topbar_admin_url": "/admin/backend/pedido/",
    },
    "pago": {
        "page_kicker": "CRUD de pago",
        "page_heading": "Gestion de pagos",
        "page_copy": "Aqui puedes registrar, editar y eliminar pagos vinculados a pedidos, controlando montos, moneda, metodo y estado dentro del mismo modulo.",
        "topbar_back_url": "/backend/prestamos/",
        "topbar_back_label": "Volver a prestamos",
        "topbar_admin_url": "/admin/backend/pago/",
    },
}


def _base_context(active_section, **extra_context):
    context = {"active_section": active_section}

    for key, model in BASE_COUNT_MODELS.items():
        context[key] = model.objects.count()

    context.update(
        {
            "pedidos_pendientes": Pedido.objects.filter(estado__iexact="pendiente").count(),
            "productos_activos": Producto.objects.filter(estado=True).count(),
            "descuentos_activos": Descuento.objects.filter(estado=True).count(),
            "pagos_completados": Pago.objects.filter(estado__iexact="completado").count(),
        }
    )
    context.update(PAGE_META.get(active_section, {}))
    context.update(extra_context)
    return context


@login_required
def backend_home(request):
    return redirect("catalogo")


@login_required
def prestamos_view(request):
    context = _base_context(
        "prestamos",
        pedidos_recientes=Pedido.objects.select_related("persona").order_by("-fecha")[:8],
        carritos_recientes=Carrito.objects.select_related("persona").order_by("-creado")[:6],
        pagos_recientes=Pago.objects.select_related("pedido").order_by("-fecha")[:6],
    )
    return render(request, "prestamos.html", context)


@login_required
def catalogo_view(request):
    context = _base_context(
        "catalogo",
        productos=Producto.objects.select_related("categoria", "marca", "proveedor").order_by("nombre")[:8],
        categorias=Categoria.objects.order_by("-fecha_creacion")[:6],
        marcas=Marca.objects.order_by("-fecha_creacion")[:6],
        proveedores=Proveedor.objects.select_related("persona").order_by("-fecha_registro")[:6],
    )
    return render(request, "catalogo.html", context)


@login_required
def reportes_view(request):
    context = _base_context(
        "reportes",
        stock_total=Producto.objects.aggregate(total=Sum("stock"))["total"] or 0,
        ventas_total=Pedido.objects.aggregate(total=Sum("total"))["total"] or 0,
        pagos_total_monto=Pago.objects.aggregate(total=Sum("monto"))["total"] or 0,
        pedidos_estado={
            "pendiente": Pedido.objects.filter(estado__iexact="pendiente").count(),
            "completado": Pedido.objects.filter(estado__iexact="completado").count(),
            "cancelado": Pedido.objects.filter(estado__iexact="cancelado").count(),
        },
        descuentos=Descuento.objects.order_by("-fecha_inicio")[:6],
    )
    return render(request, "reportes.html", context)


@login_required
def configuracion_view(request):
    context = _base_context(
        "configuracion",
        descuentos=Descuento.objects.order_by("-fecha_inicio")[:8],
        categorias=Categoria.objects.order_by("nombre")[:8],
        marcas=Marca.objects.order_by("nombre")[:8],
        proveedores=Proveedor.objects.select_related("persona").order_by("ruc")[:8],
    )
    return render(request, "configuracion.html", context)


@login_required
def categoria_view(request, pk=None):
    categoria_actual = get_object_or_404(Categoria, pk=pk) if pk else None

    if request.method == "POST":
        form = CategoriaForm(request.POST, instance=categoria_actual)
        if form.is_valid():
            form.save()
            if categoria_actual:
                messages.success(request, "La categoria se actualizo correctamente.")
            else:
                messages.success(request, "La categoria se creo correctamente.")
            return redirect("categoria")
    else:
        form = CategoriaForm(instance=categoria_actual)

    context = _base_context(
        "categoria",
        form=form,
        categoria_actual=categoria_actual,
        categorias=Categoria.objects.order_by("nombre"),
        total_activas=Categoria.objects.filter(estado=True).count(),
        total_con_descripcion=Categoria.objects.exclude(descripcion__isnull=True).exclude(descripcion="").count(),
    )
    return render(request, "categoria.html", context)


@login_required
def categoria_delete_view(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)

    if request.method == "POST":
        categoria.delete()
        messages.success(request, "La categoria se elimino correctamente.")
        return redirect("categoria")

    return redirect("categoria")


@login_required
def descuento_view(request, pk=None):
    descuento_actual = get_object_or_404(Descuento, pk=pk) if pk else None

    if request.method == "POST":
        form = DescuentoForm(request.POST, instance=descuento_actual)
        if form.is_valid():
            form.save()
            if descuento_actual:
                messages.success(request, "El descuento se actualizo correctamente.")
            else:
                messages.success(request, "El descuento se creo correctamente.")
            return redirect("descuento")
    else:
        form = DescuentoForm(instance=descuento_actual)

    context = _base_context(
        "descuento",
        form=form,
        descuento_actual=descuento_actual,
        descuentos=Descuento.objects.order_by("-fecha_inicio"),
        total_activos=Descuento.objects.filter(estado=True).count(),
        promedio_descuento=Descuento.objects.aggregate(total=Sum("porcentaje"))["total"] or 0,
    )
    return render(request, "descuento.html", context)


@login_required
def descuento_delete_view(request, pk):
    descuento = get_object_or_404(Descuento, pk=pk)

    if request.method == "POST":
        descuento.delete()
        messages.success(request, "El descuento se elimino correctamente.")
        return redirect("descuento")

    return redirect("descuento")


@login_required
def marca_view(request, pk=None):
    marca_actual = get_object_or_404(Marca, pk=pk) if pk else None

    if request.method == "POST":
        form = MarcaForm(request.POST, instance=marca_actual)
        if form.is_valid():
            form.save()
            if marca_actual:
                messages.success(request, "La marca se actualizo correctamente.")
            else:
                messages.success(request, "La marca se creo correctamente.")
            return redirect("marca")
    else:
        form = MarcaForm(instance=marca_actual)

    context = _base_context(
        "marca",
        form=form,
        marca_actual=marca_actual,
        marcas=Marca.objects.order_by("nombre"),
        total_destacadas=Marca.objects.filter(destacados=True).count(),
        total_activas=Marca.objects.filter(estado=True).count(),
    )
    return render(request, "marca.html", context)


@login_required
def proveedor_view(request, pk=None):
    proveedor_actual = get_object_or_404(Proveedor, pk=pk) if pk else None

    if request.method == "POST":
        form = ProveedorForm(request.POST, instance=proveedor_actual)
        if form.is_valid():
            form.save()
            if proveedor_actual:
                messages.success(request, "El proveedor se actualizo correctamente.")
            else:
                messages.success(request, "El proveedor se creo correctamente.")
            return redirect("proveedor")
    else:
        form = ProveedorForm(instance=proveedor_actual)

    context = _base_context(
        "proveedor",
        form=form,
        proveedor_actual=proveedor_actual,
        proveedores=Proveedor.objects.select_related("persona").order_by("persona__apellido", "persona__nombre"),
        total_activos=Proveedor.objects.filter(estado=True).count(),
        total_con_telefono=Proveedor.objects.exclude(telefono_empresa__isnull=True).exclude(telefono_empresa="").count(),
    )
    return render(request, "proveedor.html", context)


@login_required
def proveedor_delete_view(request, pk):
    proveedor = get_object_or_404(Proveedor, pk=pk)

    if request.method == "POST":
        proveedor.delete()
        messages.success(request, "El proveedor se elimino correctamente.")
        return redirect("proveedor")

    return redirect("proveedor")


@login_required
def producto_view(request, pk=None):
    producto_actual = get_object_or_404(Producto, pk=pk) if pk else None

    if request.method == "POST":
        form = ProductoForm(request.POST, instance=producto_actual)
        if form.is_valid():
            form.save()
            if producto_actual:
                messages.success(request, "El producto se actualizo correctamente.")
            else:
                messages.success(request, "El producto se creo correctamente.")
            return redirect("producto")
    else:
        form = ProductoForm(instance=producto_actual)

    context = _base_context(
        "producto",
        form=form,
        producto_actual=producto_actual,
        productos=Producto.objects.select_related("categoria", "marca", "proveedor").prefetch_related("descuento").order_by("nombre"),
        total_con_stock=Producto.objects.filter(stock__gt=0).count(),
        total_con_descuento=Producto.objects.filter(descuento__isnull=False).distinct().count(),
    )
    return render(request, "producto.html", context)


@login_required
def producto_delete_view(request, pk):
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == "POST":
        producto.delete()
        messages.success(request, "El producto se elimino correctamente.")
        return redirect("producto")

    return redirect("producto")


@login_required
def pedido_view(request, pk=None):
    pedido_actual = get_object_or_404(Pedido, pk=pk) if pk else None

    if request.method == "POST":
        form = PedidoForm(request.POST, instance=pedido_actual)
        if form.is_valid():
            form.save()
            if pedido_actual:
                messages.success(request, "El pedido se actualizo correctamente.")
            else:
                messages.success(request, "El pedido se creo correctamente.")
            return redirect("pedido")
    else:
        form = PedidoForm(instance=pedido_actual)

    context = _base_context(
        "pedido",
        form=form,
        pedido_actual=pedido_actual,
        pedidos=Pedido.objects.select_related("persona").order_by("-fecha"),
        total_pagados=Pedido.objects.filter(estado_pago=True).count(),
        ventas_acumuladas=Pedido.objects.aggregate(total=Sum("total"))["total"] or 0,
    )
    return render(request, "pedido.html", context)


@login_required
def pedido_delete_view(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk)

    if request.method == "POST":
        pedido.delete()
        messages.success(request, "El pedido se elimino correctamente.")
        return redirect("pedido")

    return redirect("pedido")


@login_required
def pago_view(request, pk=None):
    pago_actual = get_object_or_404(Pago, pk=pk) if pk else None

    if request.method == "POST":
        form = PagoForm(request.POST, instance=pago_actual)
        if form.is_valid():
            form.save()
            if pago_actual:
                messages.success(request, "El pago se actualizo correctamente.")
            else:
                messages.success(request, "El pago se creo correctamente.")
            return redirect("pago")
    else:
        form = PagoForm(instance=pago_actual)

    context = _base_context(
        "pago",
        form=form,
        pago_actual=pago_actual,
        pagos=Pago.objects.select_related("pedido", "pedido__persona").order_by("-fecha"),
        total_completados=Pago.objects.filter(estado__iexact="completado").count(),
        monto_acumulado=Pago.objects.aggregate(total=Sum("monto"))["total"] or 0,
    )
    return render(request, "pago.html", context)


@login_required
def pago_delete_view(request, pk):
    pago = get_object_or_404(Pago, pk=pk)

    if request.method == "POST":
        pago.delete()
        messages.success(request, "El pago se elimino correctamente.")
        return redirect("pago")

    return redirect("pago")


@login_required
def marca_delete_view(request, pk):
    marca = get_object_or_404(Marca, pk=pk)

    if request.method == "POST":
        marca.delete()
        messages.success(request, "La marca se elimino correctamente.")
        return redirect("marca")

    return redirect("marca")


@login_required
def carrito_view(request):
    context = _base_context(
        "carrito",
        carritos=Carrito.objects.select_related("persona").order_by("-creado"),
        total_activos=Carrito.objects.filter(estado="activo").count(),
        total_personas_con_carrito=Carrito.objects.values("persona").distinct().count(),
    )
    return render(request, "carrito.html", context)
