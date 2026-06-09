import uuid

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models


positive_money_validator = [MinValueValidator(0)]
positive_quantity_validator = [MinValueValidator(1)]
ruc_validator = RegexValidator(
    regex=r"^\d{11}$",
    message="El RUC debe contener exactamente 11 digitos.",
)



class Categoria(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True, null=True)
    estado = models.BooleanField(default=True)
    imagen = models.CharField(max_length=255, blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre


class Marca(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=100, unique=True)
    pais_origen = models.CharField(max_length=100, blank=True, null=True)
    estado = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    sitio_web = models.URLField(blank=True, null=True)
    destacados = models.BooleanField(default=False)

    class Meta:
        ordering = ["nombre"]
        verbose_name = "Marca"
        verbose_name_plural = "Marcas"

    def __str__(self):
        return self.nombre


class Proveedor(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    persona = models.ForeignKey(
        "limbo.Persona",
        on_delete=models.CASCADE,
        related_name="proveedores",
    )
    ruc = models.CharField(max_length=11, unique=True, validators=[ruc_validator])
    telefono_empresa = models.CharField(max_length=15, blank=True, null=True)
    direccion_empresa = models.CharField(max_length=255, blank=True, null=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    estado = models.BooleanField(default=True)
    puntuacion = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
    )

    class Meta:
        ordering = ["persona__apellido", "persona__nombre"]
        verbose_name = "Proveedor"
        verbose_name_plural = "Proveedores"

    def __str__(self):
        return f"{self.persona} - {self.ruc}"

class Descuento(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    porcentaje = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    fecha_inicio = models.DateTimeField()
    fecha_fin = models.DateTimeField()
    limite_uso = models.IntegerField(default=1, validators=positive_quantity_validator)
    estado = models.BooleanField(default=True)

    def clean(self):
        super().clean()
        if self.fecha_fin <= self.fecha_inicio:
            raise ValidationError({"fecha_fin": "La fecha fin debe ser posterior a la fecha inicio."})

    def __str__(self):
        return f"Descuento {self.porcentaje}%"

class Producto(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    precio = models.DecimalField(max_digits=10, decimal_places=2, validators=positive_money_validator)
    stock = models.IntegerField(validators=positive_money_validator)
    imagen = models.CharField(max_length=255, blank=True, null=True)
    estado = models.BooleanField(default=True)
    descuento = models.ManyToManyField(Descuento, blank=True)
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE)
    marca = models.ForeignKey(Marca, on_delete=models.CASCADE)
    proveedor = models.ForeignKey(Proveedor, on_delete=models.CASCADE)

    def __str__(self):
        return self.nombre



class Carrito(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    persona = models.ForeignKey("limbo.Persona", on_delete=models.CASCADE)
    creado = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=20, default="activo")
    

    def __str__(self):
        return f"Carrito de {self.persona}"


class DetalleCarrito(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    carrito = models.ForeignKey(Carrito, on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.IntegerField(validators=positive_quantity_validator)

    class Meta:
        unique_together = ("carrito", "producto")

    def clean(self):
        super().clean()
        if self.producto_id and self.cantidad and self.cantidad > self.producto.stock:
            raise ValidationError({"cantidad": "La cantidad no puede superar el stock disponible."})

    def __str__(self):
        return f"{self.producto} x {self.cantidad}"


class Pedido(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    persona = models.ForeignKey("limbo.Persona", on_delete=models.CASCADE)
    fecha = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, validators=positive_money_validator)
    estado = models.CharField(max_length=20, default="pendiente")
    numer_pedido = models.CharField(max_length=20, unique=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, validators=positive_money_validator)
    descuento = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, validators=positive_money_validator)
    impuesto = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, validators=positive_money_validator)
    costo_envio = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, validators=positive_money_validator)
    metodo_pago = models.CharField(max_length=50, blank=True, null=True)
    metodo_pago_detalle = models.CharField(max_length=255, blank=True, null=True)
    estado_pago = models.BooleanField(default=False)

    def clean(self):
        super().clean()
        if self.descuento and self.subtotal and self.descuento > self.subtotal:
            raise ValidationError({"descuento": "El descuento no puede ser mayor que el subtotal."})

        total_esperado = self.subtotal - self.descuento + self.impuesto + self.costo_envio
        if self.total != total_esperado:
            raise ValidationError({"total": "El total debe ser igual a subtotal - descuento + impuesto + costo de envio."})

    def __str__(self):
        return f"Pedido {self.id} - {self.persona}"


class DetallePedido(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.IntegerField(validators=positive_quantity_validator)
    precio = models.DecimalField(max_digits=10, decimal_places=2, validators=positive_money_validator)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, validators=positive_money_validator)
    precio_final = models.DecimalField(max_digits=10, decimal_places=2, validators=positive_money_validator)

    class Meta:
        unique_together = ("pedido", "producto")

    def clean(self):
        super().clean()
        subtotal_esperado = self.cantidad * self.precio
        if self.subtotal != subtotal_esperado:
            raise ValidationError({"subtotal": "El subtotal debe ser igual a cantidad por precio."})

        if self.precio_final > self.subtotal:
            raise ValidationError({"precio_final": "El precio final no puede ser mayor que el subtotal."})

    def __str__(self):
        return f"{self.producto} x {self.cantidad}"


class Pago(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE)
    monto = models.DecimalField(max_digits=10, decimal_places=2, validators=positive_money_validator)
    metodo = models.CharField(max_length=50)
    fecha = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=20, default="pendiente")
    referencia = models.CharField(max_length=255, blank=True, null=True)
    moneda = models.CharField(max_length=10, default="USD")

    def clean(self):
        super().clean()
        if self.pedido_id and self.monto and self.monto > self.pedido.total:
            raise ValidationError({"monto": "El monto no puede ser mayor que el total del pedido."})

    def __str__(self):
        return f"Pago {self.id} - Pedido {self.pedido.id}"
