from django.contrib import admin

from .models import Persona, TablaBase, Usuario


@admin.register(Persona)
class PersonaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "apellido", "correo", "telefono")
    search_fields = ("nombre", "apellido", "correo")
    ordering = ("apellido", "nombre")


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ("user", "persona", "activo", "fecha_creacion")
    search_fields = ("user__username", "user__email", "persona__nombre", "persona__apellido")
    list_filter = ("activo", "fecha_creacion")
    ordering = ("-fecha_creacion",)
    autocomplete_fields = ("user", "persona")


@admin.register(TablaBase)
class TablaBaseAdmin(admin.ModelAdmin):
    list_display = ("nombre", "estado", "creado")
    search_fields = ("nombre", "descripcion")
    list_filter = ("estado", "creado")
    ordering = ("-creado",)
