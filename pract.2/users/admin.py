from django.contrib import admin
from .models import Persona, Rol, Perfil, Icono, RolPermiso

admin.site.register(Persona)
admin.site.register(Rol)
admin.site.register(Perfil)
admin.site.register(Icono)
admin.site.register(RolPermiso)
# Register your models here.
