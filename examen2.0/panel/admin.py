from django.contrib import admin

from .models import Categoria, Coleccion, Funko, HeroMedia


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre",)
    search_fields = ("nombre",)


@admin.register(Coleccion)
class ColeccionAdmin(admin.ModelAdmin):
    list_display = ("nombre", "activa")
    search_fields = ("nombre",)
    list_filter = ("activa",)


@admin.register(Funko)
class FunkoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "categoria", "coleccion", "precio", "stock", "destacado")
    list_filter = ("categoria", "coleccion", "destacado")
    search_fields = ("nombre", "descripcion")


@admin.register(HeroMedia)
class HeroMediaAdmin(admin.ModelAdmin):
    list_display = ("titulo", "tipo", "frame_total", "activo", "actualizado")
    list_filter = ("tipo", "activo")
    search_fields = ("titulo", "descripcion")
