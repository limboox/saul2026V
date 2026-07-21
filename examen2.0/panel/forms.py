from django import forms

from .models import Categoria, Coleccion, Funko, HeroMedia


class BaseStyledForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "form-select"
            elif isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = "form-check-input"
            else:
                field.widget.attrs["class"] = "form-control"


class CategoriaForm(BaseStyledForm):
    class Meta:
        model = Categoria
        fields = ["nombre", "descripcion"]


class ColeccionForm(BaseStyledForm):
    class Meta:
        model = Coleccion
        fields = ["nombre", "descripcion", "activa"]


class FunkoForm(BaseStyledForm):
    class Meta:
        model = Funko
        fields = [
            "nombre",
            "descripcion",
            "precio",
            "stock",
            "destacado",
            "categoria",
            "coleccion",
            "imagen_url",
        ]


class HeroMediaForm(BaseStyledForm):
    class Meta:
        model = HeroMedia
        fields = [
            "titulo",
            "descripcion",
            "archivo",
            "tipo",
            "frame_prefix",
            "frame_total",
            "frame_padding",
            "frame_extension",
            "activo",
        ]
        widgets = {
            "archivo": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "tipo": forms.Select(attrs={"class": "form-select"}),
            "frame_prefix": forms.TextInput(attrs={"class": "form-control"}),
            "frame_total": forms.NumberInput(attrs={"class": "form-control", "min": "1"}),
            "frame_padding": forms.NumberInput(attrs={"class": "form-control", "min": "1"}),
            "frame_extension": forms.TextInput(attrs={"class": "form-control"}),
        }
