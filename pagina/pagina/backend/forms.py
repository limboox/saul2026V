from django import forms

from limbo.models import Persona

from .models import Categoria, Descuento, Marca, Pago, Pedido, Producto, Proveedor


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ("nombre", "descripcion", "imagen", "estado")
        widgets = {
            "nombre": forms.TextInput(attrs={"placeholder": "Nombre de la categoria"}),
            "descripcion": forms.Textarea(attrs={"placeholder": "Describe la categoria", "rows": 4}),
            "imagen": forms.TextInput(attrs={"placeholder": "Ruta o referencia de la imagen"}),
        }


class MarcaForm(forms.ModelForm):
    class Meta:
        model = Marca
        fields = ("nombre", "pais_origen", "sitio_web", "destacados", "estado")
        widgets = {
            "nombre": forms.TextInput(attrs={"placeholder": "Nombre de la marca"}),
            "pais_origen": forms.TextInput(attrs={"placeholder": "Pais de origen"}),
            "sitio_web": forms.URLInput(attrs={"placeholder": "https://ejemplo.com"}),
        }


class DescuentoForm(forms.ModelForm):
    class Meta:
        model = Descuento
        fields = ("porcentaje", "fecha_inicio", "fecha_fin", "limite_uso", "estado")
        widgets = {
            "porcentaje": forms.NumberInput(attrs={"step": "0.01", "min": "0", "max": "100"}),
            "fecha_inicio": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "fecha_fin": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "limite_uso": forms.NumberInput(attrs={"min": "1"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in ("fecha_inicio", "fecha_fin"):
            value = self.initial.get(field_name) or getattr(self.instance, field_name, None)
            if value:
                self.initial[field_name] = value.strftime("%Y-%m-%dT%H:%M")


class ProveedorForm(forms.ModelForm):
    class Meta:
        model = Proveedor
        fields = ("persona", "ruc", "telefono_empresa", "direccion_empresa", "puntuacion", "estado")
        widgets = {
            "ruc": forms.TextInput(attrs={"placeholder": "RUC de 11 digitos"}),
            "telefono_empresa": forms.TextInput(attrs={"placeholder": "Telefono del proveedor"}),
            "direccion_empresa": forms.Textarea(attrs={"placeholder": "Direccion del proveedor", "rows": 3}),
            "puntuacion": forms.NumberInput(attrs={"step": "0.01", "min": "0", "max": "5"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["persona"].queryset = Persona.objects.order_by("apellido", "nombre")


class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = (
            "nombre",
            "descripcion",
            "precio",
            "stock",
            "imagen",
            "estado",
            "descuento",
            "categoria",
            "marca",
            "proveedor",
        )
        widgets = {
            "nombre": forms.TextInput(attrs={"placeholder": "Nombre del producto"}),
            "descripcion": forms.Textarea(attrs={"placeholder": "Describe el producto", "rows": 4}),
            "precio": forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
            "stock": forms.NumberInput(attrs={"min": "0"}),
            "imagen": forms.TextInput(attrs={"placeholder": "Ruta o referencia de la imagen"}),
            "descuento": forms.SelectMultiple(attrs={"size": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["categoria"].queryset = Categoria.objects.order_by("nombre")
        self.fields["marca"].queryset = Marca.objects.order_by("nombre")
        self.fields["proveedor"].queryset = Proveedor.objects.select_related("persona").order_by("persona__apellido", "persona__nombre")
        self.fields["descuento"].queryset = Descuento.objects.order_by("-fecha_inicio")


class PedidoForm(forms.ModelForm):
    class Meta:
        model = Pedido
        fields = (
            "persona",
            "numer_pedido",
            "subtotal",
            "descuento",
            "impuesto",
            "costo_envio",
            "total",
            "estado",
            "metodo_pago",
            "metodo_pago_detalle",
            "estado_pago",
        )
        widgets = {
            "numer_pedido": forms.TextInput(attrs={"placeholder": "Codigo del pedido"}),
            "subtotal": forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
            "descuento": forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
            "impuesto": forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
            "costo_envio": forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
            "total": forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
            "metodo_pago": forms.TextInput(attrs={"placeholder": "Metodo de pago"}),
            "metodo_pago_detalle": forms.Textarea(attrs={"placeholder": "Detalle adicional del pago", "rows": 3}),
            "estado": forms.TextInput(attrs={"placeholder": "pendiente, completado, cancelado"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["persona"].queryset = Persona.objects.order_by("apellido", "nombre")


class PagoForm(forms.ModelForm):
    class Meta:
        model = Pago
        fields = ("pedido", "monto", "metodo", "estado")
        widgets = {
            "monto": forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
            "metodo": forms.TextInput(attrs={"placeholder": "Metodo de pago (tarjeta, transferencia, etc.)"}),
            "estado": forms.TextInput(attrs={"placeholder": "pendiente, completado, rechazado"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["pedido"].queryset = Pedido.objects.select_related("persona").order_by("-fecha")
