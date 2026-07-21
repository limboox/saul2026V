from django.db import models


class Categoria(models.Model):
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Categorias"

    def __str__(self):
        return self.nombre


class Coleccion(models.Model):
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True)
    activa = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class Funko(models.Model):
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    destacado = models.BooleanField(default=False)
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT)
    coleccion = models.ForeignKey(Coleccion, on_delete=models.PROTECT)
    imagen_url = models.URLField(blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre


class HeroMedia(models.Model):
    TIPOS = [
        ("video", "Video"),
        ("frames", "Secuencia de fotogramas"),
    ]

    titulo = models.CharField(max_length=120, default="Hero principal")
    descripcion = models.TextField(blank=True)
    archivo = models.FileField(upload_to="hero_media/", blank=True, null=True)
    tipo = models.CharField(max_length=20, choices=TIPOS, default="video")
    frame_prefix = models.CharField(max_length=120, default="lego2_")
    frame_total = models.PositiveIntegerField(default=105)
    frame_padding = models.PositiveIntegerField(default=4)
    frame_extension = models.CharField(max_length=12, default="jpg")
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Media del hero"
        verbose_name_plural = "Media del hero"
        ordering = ["-activo", "-actualizado"]

    def __str__(self):
        return self.titulo
