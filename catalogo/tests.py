import filecmp

from django.test import TestCase, RequestFactory
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth.models import User
from django.conf import settings
from django.urls import reverse

from .models import Producto
from catalogo import views

MIME_JPG = 'image/jpeg'
MIME_PNG = 'image/png'

def archivo_post(path, tipo_mime):
    """Función de ayuda para subir archivos en requests POST."""
    with open(path, 'rb') as fh:
        contenido = fh.read()

    return SimpleUploadedFile(
        name=f"test_{path}",
        content=contenido,
        content_type=tipo_mime
    )


# Create your tests here.
class MenuTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.imagenes_dir = settings.BASE_DIR / 'imagenes_prueba'
        self.user = User.objects.create_user(username="tester", password="123")

    def validar_objeto(self, objeto, **kwargs):
        """Función de ayuda para validar datos de un objeto del modelo. Si
        los valores del objeto coinciden con los valores en kwargs para
        sus claves respectivas retorna True, en caso contrario se retorna
        False."""
        for campo, valor in kwargs.items():
            if getattr(objeto, campo) != valor:
                return False

        return True

    # Pruebas de entrada correcta

    def test_registrar_producto(self):
        """Se debe registrar el producto de forma correcta."""
        cant_objetos_inicial = Producto.objects.count()
        imagen_producto = self.imagenes_dir / 'empanadas.jpg'

        datos_producto = {
            'nombre': 'Empanada de pino',
            'descripcion': 'Una empanada de pino fresca y casera',
            'precio': 3000,
            'imagen': archivo_post(imagen_producto, MIME_JPG),
        }

        request = self.factory.post(
            reverse("registrar_producto"),
            data = datos_producto,
        )

        request.user = self.user

        respuesta = views.registrar_producto(request)

        # Probar si la aplicación indica que POST tuvo exito en la respuesta
        self.assertEqual(respuesta.status_code, 302)

        # Probar si se creo un producto
        self.assertEqual(Producto.objects.count(), cant_objetos_inicial + 1)

        objeto_creado = Producto.objects.order_by("-fecha_creacion").first()

        # Probar si el producto se registro en la BD correctamente.
        self.assertTrue(self.validar_objeto(
            objeto_creado,
            nombre=datos_producto['nombre'],
            descripcion=datos_producto['descripcion'],
            precio=datos_producto['precio'],
            activo=True,
        ))

        # Probar si la imagen se almacenó correctamente. filecmp.cmp
        # compara dos archivos byte-a-byte, retornando True si son iguales
        # y False en caso contrario.
        self.assertTrue(
            filecmp.cmp(objeto_creado.imagen.path, imagen_producto)
        )


    def test_editar_producto(self):
        """Se debe editar los datos de un producto registrado de forma correcta."""

    def test_habilitar_producto(self):
        """Se debe habilitar un producto registrado correctamente."""

    def test_deshabilitar_producto(self):
        """Se debe deshabilitar un producto registrado correctamente."""

    # Pruebas de entrada invalida

    def test_precio_invalido(self):
        """La aplicacion debe rechazar el registro de un producto
        con un precio invalido."""

    def test_duplicado(self):
        """La aplicacion debe rechazar el registro de un producto
        que ya fue registrado antes."""