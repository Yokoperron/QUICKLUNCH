from django import forms

from .models import Menu, Producto


class ProductoForm(forms.ModelForm):
    """Formulario administrativo para registrar y editar productos."""

    def clean_nombre(self):
        """Normaliza el nombre e impide duplicados sin distinguir mayúsculas."""
        nombre = self.cleaned_data["nombre"].strip()
        if not nombre:
            raise forms.ValidationError("El nombre del producto es obligatorio.")

        duplicados = Producto.objects.filter(nombre__iexact=nombre)
        if self.instance.pk:
            duplicados = duplicados.exclude(pk=self.instance.pk)
        if duplicados.exists():
            raise forms.ValidationError("Ya existe un producto con ese nombre.")
        return nombre

    def clean_precio(self):
        """Rechaza precios negativos antes de guardar el producto."""
        precio = self.cleaned_data["precio"]
        if precio < 0:
            raise forms.ValidationError(
                "El precio debe ser mayor o igual a 0."
            )
        return precio

    class Meta:
        model = Producto
        fields = ["nombre", "descripcion", "precio", "imagen"]
        widgets = {
            "nombre": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Nombre del producto",
            }),
            "descripcion": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Descripcion del producto",
            }),
            "precio": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Precio del producto",
                "min": "0",
                "step": "0.01",
            }),
        }


class MenuForm(forms.Form):
    """Valida la fecha y los productos activos que compondrán un menú."""

    fecha = forms.DateField(
        label="Fecha del menú",
        widget=forms.DateInput(attrs={
            "type": "date",
            "class": "form-control",
        }),
    )

    productos = forms.ModelMultipleChoiceField(
        queryset=Producto.objects.filter(activo=True).order_by("nombre"),
        widget=forms.CheckboxSelectMultiple,
        label="Seleccionar productos",
        required=True,
        error_messages={
            "required": "Debes seleccionar al menos un producto para el menú.",
        },
    )

    def clean_fecha(self):
        """Impide crear más de un menú para la misma fecha."""
        fecha = self.cleaned_data["fecha"]
        if Menu.objects.filter(fecha=fecha).exists():
            raise forms.ValidationError(
                "Ya existe un menú para esta fecha."
            )
        return fecha

    def clean_productos(self):
        """Confirma que todos los productos seleccionados continúen activos."""
        productos = list(self.cleaned_data["productos"])
        campo = self.add_prefix("productos")
        obtener_lista = getattr(self.data, "getlist", None)
        ids_enviados = (
            obtener_lista(campo)
            if obtener_lista
            else self.data.get(campo, [])
        )
        if isinstance(ids_enviados, str):
            ids_enviados = [ids_enviados]
        ids = {int(valor) for valor in ids_enviados}
        activos = set(
            Producto.objects.filter(pk__in=ids, activo=True)
            .values_list("pk", flat=True)
        )
        if activos != ids:
            raise forms.ValidationError(
                "No puedes agregar productos deshabilitados. Actualiza la página e inténtalo nuevamente."
            )
        return productos
