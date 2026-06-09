from django.contrib import admin

from .models import (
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


class DetalleCarritoInline(admin.TabularInline):
    model = DetalleCarrito
    extra = 0
    autocomplete_fields = ("producto",)


class DetallePedidoInline(admin.TabularInline):
    model = DetallePedido
    extra = 0
    autocomplete_fields = ("producto",)


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "estado", "fecha_creacion")
    search_fields = ("nombre", "descripcion")
    list_filter = ("estado", "fecha_creacion")
    ordering = ("nombre",)


@admin.register(Marca)
class MarcaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "pais_origen", "estado", "destacados", "fecha_creacion")
    search_fields = ("nombre", "pais_origen")
    list_filter = ("estado", "destacados", "fecha_creacion")
    ordering = ("nombre",)


@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ("persona", "ruc", "telefono_empresa", "estado", "puntuacion", "fecha_registro")
    search_fields = (
        "persona__nombre",
        "persona__apellido",
        "persona__correo",
        "ruc",
        "telefono_empresa",
    )
    list_filter = ("estado", "fecha_registro")
    ordering = ("persona__apellido", "persona__nombre")
    autocomplete_fields = ("persona",)


@admin.register(Descuento)
class DescuentoAdmin(admin.ModelAdmin):
    list_display = ("porcentaje", "limite_uso", "estado", "fecha_inicio", "fecha_fin")
    search_fields = ("porcentaje",)
    list_filter = ("estado", "fecha_inicio", "fecha_fin")
    ordering = ("-fecha_inicio",)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "categoria", "marca", "proveedor", "precio", "stock", "estado")
    search_fields = ("nombre", "descripcion", "categoria__nombre", "marca__nombre", "proveedor__persona__nombre")
    list_filter = ("estado", "categoria", "marca", "descuento")
    ordering = ("nombre",)
    autocomplete_fields = ("categoria", "marca", "proveedor", "descuento")


@admin.register(Carrito)
class CarritoAdmin(admin.ModelAdmin):
    list_display = ("persona", "estado", "creado")
    search_fields = ("persona__nombre", "persona__apellido", "persona__correo")
    list_filter = ("estado", "creado")
    ordering = ("-creado",)
    autocomplete_fields = ("persona",)
    inlines = (DetalleCarritoInline,)


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ("numer_pedido", "persona", "estado", "total", "estado_pago", "fecha")
    search_fields = ("numer_pedido", "persona__nombre", "persona__apellido", "persona__correo")
    list_filter = ("estado", "estado_pago", "fecha", "metodo_pago")
    ordering = ("-fecha",)
    autocomplete_fields = ("persona",)
    inlines = (DetallePedidoInline,)


@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):
    list_display = ("pedido", "monto", "moneda", "metodo", "estado", "fecha")
    search_fields = ("pedido__numer_pedido", "metodo", "referencia")
    list_filter = ("estado", "metodo", "moneda", "fecha")
    ordering = ("-fecha",)
    autocomplete_fields = ("pedido",)


@admin.register(DetalleCarrito)
class DetalleCarritoAdmin(admin.ModelAdmin):
    list_display = ("carrito", "producto", "cantidad")
    search_fields = ("carrito__persona__nombre", "carrito__persona__apellido", "producto__nombre")
    autocomplete_fields = ("carrito", "producto")


@admin.register(DetallePedido)
class DetallePedidoAdmin(admin.ModelAdmin):
    list_display = ("pedido", "producto", "cantidad", "precio", "subtotal", "precio_final")
    search_fields = ("pedido__numer_pedido", "producto__nombre")
    autocomplete_fields = ("pedido", "producto")
