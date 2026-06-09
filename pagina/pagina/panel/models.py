import uuid

from django.db import models
from limbo.models import User


class Permisos(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    estado = models.CharField(max_length=100)
    persona= models.ForeignKey()
    fecha_permisos = models.ForeignKey()

class Detalle_permisos(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    estado = models.CharField(max_length=100)
    Permisos = models.ForeignKey(Permisos,)
    

class Roles(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    estado = models.CharField(max_length=100)
    Detalle_permisos = models.ForeignKey()


class Detalles_roles(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    estado = models.CharField(max_length=100)
    roles = models.ForeignKey(Roles,)
    User = models.ForeignKey(User,)
