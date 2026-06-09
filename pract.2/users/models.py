from django.db import models
from django.contrib.auth.models import User


class Persona(models.Model):
    dni = models.CharField(max_length=8)
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)

    def __str__(self):
        return self.nombres

class Rol(models.Model):
    nombre = models.CharField(max_length=50)

    def __str__(self):
        return self.nombre

class Perfil(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    persona = models.ForeignKey(Persona, on_delete=models.CASCADE)
    rol = models.ForeignKey(Rol, on_delete=models.CASCADE)

    def __str__(self):
        return self.user.username
    
class Icono(models.Model):
    nombre = models.CharField(max_length=100)
    imagen = models.ImageField(upload_to='iconos/')

    def __str__(self):
        return self.nombre
    
class RolPermiso(models.Model):
    rol = models.ForeignKey(Rol, on_delete=models.CASCADE)
    modulo = models.CharField(max_length=100)
    permiso = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.rol} - {self.modulo}"