
from django import forms
from .models import Menu, Producto


class ProductoForm(forms.ModelForm):
    """Formulario para registrar y editar productos del catálogo."""

    def clean_nombre(self):
        nombre = self.cleaned_data["nombre"].strip()
        if not nombre:
            raise forms.ValidationError("El nombre del producto es obligatorio.")
        duplicados = Producto.objects.filter(nombre__iexact=nombre)
        if self.instance.pk:
            duplicados = duplicados.exclude(pk=self.instance.pk)
        if duplicados.exists():
            raise forms.ValidationError("Ya existe un producto con ese nombre.")
        return nombre


    class Meta:
        model = Producto

        fields = [
            'nombre',
            'descripcion',
            'precio',
            'imagen'
        ]

        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del producto'
            }),

            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Descripcion del producto'
            }),

            'precio': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Precio del producto',
                'min': '0',
                'step': '0.01'
            }),

            
        }
    def clean_precio(self):
        precio = self.cleaned_data['precio']

        if precio < 0:
            raise forms.ValidationError(
                'El precio debe ser mayor o igual a 0.'
            )

        return precio


class MenuForm(forms.Form):

    fecha = forms.DateField(
        label='Fecha del menú',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )

    productos = forms.ModelMultipleChoiceField(
        queryset=Producto.objects.filter(activo=True),
        widget=forms.CheckboxSelectMultiple,
        label='Seleccionar productos'
    )

    def clean_fecha(self):
        fecha = self.cleaned_data['fecha']

        if Menu.objects.filter(fecha=fecha).exists():
            raise forms.ValidationError(
                'Ya existe un menú para esta fecha.'
            )

        return fecha
    
    def clean_productos(self):
        productos = self.cleaned_data['productos']

        for producto in productos:
            if not producto.activo:
                raise forms.ValidationError(
                    'No puedes agregar productos deshabilitados.'
                )

        return productos