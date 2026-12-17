from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.


from django.db import models

class Usuario(AbstractUser):
    class Roles(models.TextChoices):
        TRABAJADOR = 'Trabajador', 'Trabajador'
        COCINA = 'Cocina', 'Cocina'
        ADMINISTRACION = 'Administración', 'Administración'
        SISTEMA = 'Sistema', 'Sistema'

    rol = models.CharField(max_length=30, choices=Roles.choices)


class Producto(models.Model):

    imagen= models.ImageField(
        upload_to='productos/',
        blank=True,
        null=True
    )

    nombre = models.CharField(
        max_length=100,
        unique=True
    )

    descripcion = models.TextField(
        blank=True
    )

    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    activo = models.BooleanField(
        default=True
    )

    fecha_creacion = models.DateTimeField(
        auto_now_add=True
    )

    fecha_actualizacion = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.nombre


class Menu (models.Model):

    fecha= models.DateField(unique=True)

    def __str__(self):
        return f"Menu del {self.fecha}"

class MenuProducto(models.Model):
    menu = models.ForeignKey(
        Menu,
        on_delete=models.CASCADE,
        related_name='productos'
    )

    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE
        )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['menu', 'producto'],
                name='producto_unico_por_menu'
            )
        ]

    def __str__(self):
        return f"{self.producto.nombre} - {self.menu.fecha}"


class Historial(models.Model):
    usuario = models.CharField(max_length=150)
    accion = models.CharField(max_length=100)
    descripcion = models.CharField(max_length=255)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.accion} - {self.usuario}"