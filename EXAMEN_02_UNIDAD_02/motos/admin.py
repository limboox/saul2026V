from django.contrib import admin
from .models import Marca
from .models import Categoria  
from .models import Moto
from .models import Persona
from .models import Usuario


admin.site.register(Marca)
admin.site.register(Categoria)
admin.site.register(Moto)
admin.site.register(Persona)
admin.site.register(Usuario)

# Register your models here.
