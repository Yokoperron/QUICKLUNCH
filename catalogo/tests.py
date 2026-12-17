import filecmp
from decimal import Decimal

from django.test import TestCase, override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.conf import settings
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.exceptions import ValidationError

from .models import Historial, Producto

MIME_JPG = 'image/jpeg'
MIME_PNG = 'image/png'

def _debug_respuesta(respuesta):
    """Permite diagnosticar problemas de una respuesta."""
    print("Status:", respuesta.status_code)

    # Si es 301 o 302, verifica a dónde redirige realmente:
    if respuesta.status_code in (301, 302):
        print("Redirige a:", respuesta.url)

    # Si es 200 y usa un Form de Django, imprime los errores de validación:
    if respuesta.context and "form" in respuesta.context:
        print("Errores del form:", respuesta.context["form"].errors)


TEMP_MEDIA_ROOT = settings.BASE_DIR / 'media_testrun'

# Create your tests here.
@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class MenuTests(TestCase):
    # Crear usuario e iniciar sesion después de cada prueba
    def setUp(self):
        self.imagenes_dir = settings.BASE_DIR / 'imagenes_prueba'
        self.user = User.objects.create_user(username='tester', password='123', is_staff=True)
        self.client.force_login(self.user)

    # Cerrar sesion y elininar usuario después de cada prueba
    def tearDown(self):
        self.client.logout()
        self.user.delete()
        return super().tearDown()

    # Borra TEMP_MEDIA_ROOT al terminar de ejecutar las pruebas
    @classmethod
    def tearDownClass(cls):
        import shutil
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)
        super().tearDownClass()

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

        # Request a la vista
        imagen_producto = self.imagenes_dir / 'empanadas.jpg'
        with open(imagen_producto, 'rb') as fh_imagen:
            datos_producto = {
                'nombre': 'Empanada de pino',
                'descripcion': 'Una empanada de pino fresca y casera',
                'precio': 3000,
                'imagen': fh_imagen,
            }

            respuesta = self.client.post(
                reverse("registrar_producto"),
                datos_producto,
            )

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

        self.client.logout()


    def test_editar_producto(self):
        """Se debe editar los datos de un producto registrado de forma correcta."""
        objeto_inicial = Producto.objects.first()

        if objeto_inicial is None:
            ruta_imagen = self.imagenes_dir / 'empanadas.jpg'
            with open(ruta_imagen, 'rb') as fh_imagen:
                imagen = SimpleUploadedFile(
                    ruta_imagen.name,
                    fh_imagen.read(),
                    content_type="image/jpeg"
                )

                objeto_inicial = Producto.objects.create(
                    nombre = 'Empanada de pino',
                    descripcion = 'Una empanada de pino fresca y casera',
                    precio = 3000,
                    imagen = imagen,
                )

        cant_objetos_inicial = Producto.objects.count()

        # Request a la vista
        nuevos_datos = {
            'nombre': 'Empanada de queso',
            'descripcion': 'Una empanada de queso mantecoso',
            'precio': 2000,
        }

        respuesta = self.client.post(
            reverse("editar_producto", kwargs={'id': objeto_inicial.pk}),
            nuevos_datos,
        )

        # Probar si la aplicación indica que POST tuvo exito en la respuesta
        self.assertEqual(respuesta.status_code, 302)

        # Probar que no se hayan creado ni eliminado productos en la BD
        self.assertEqual(Producto.objects.count(), cant_objetos_inicial)

        # Probar si el producto se editó correctamente
        objeto_editado = Producto.objects.get(pk=objeto_inicial.pk)

        self.assertTrue(self.validar_objeto(
            objeto_editado,
            nombre=nuevos_datos['nombre'],
            descripcion=nuevos_datos['descripcion'],
            precio=nuevos_datos['precio'],
        ))

        # Probar que no se hayan editado otros campos
        self.assertEqual(objeto_inicial.imagen.name, objeto_editado.imagen.name)
        self.assertEqual(objeto_inicial.fecha_creacion, objeto_editado.fecha_creacion)

    def test_habilitar_producto(self):
        """Se debe habilitar un producto registrado correctamente."""

    def test_deshabilitar_producto(self):
        """Se debe deshabilitar un producto registrado correctamente."""

    # Pruebas de entrada invalida

    def test_precio_invalido(self):
        """La aplicacion debe rechazar el registro de un producto
        con un precio invalido."""
        imagen_producto = self.imagenes_dir / 'chacarero.jpg'
        cant_objetos_inicial = Producto.objects.count()

        CASOS_DE_PRUEBA = [
            Decimal('-1'),              # Precio Negativo
            'Luca',                     # No es un número
            False,                      # No es un número
            Decimal('3.141592'),        # Muchos decimales (2 es el máximo)
            Decimal('1777444666888'),   # Muchos dígitos (10 es el máximo)
        ]

        with open(imagen_producto, 'rb') as fh_imagen:
            for caso in CASOS_DE_PRUEBA:
                datos_producto = {
                    'nombre': 'Chacarero',
                    'descripcion': 'Chacarero grande con ají',
                    'precio': caso,
                    'imagen': fh_imagen,
                }

                # Intentar registrar el producto inválido
                try:
                    respuesta = self.client.post(
                        reverse("registrar_producto"),
                        datos_producto,
                    )
                except ValidationError:
                    # Suprimir ValidationError en las pruebas de
                    # "No es un número" porque harían fallar la
                    # prueba a pesar de que no se crea un objeto.
                    pass

                # Probar si no se crearon ni eliminaron objetos
                self.assertEqual(Producto.objects.count(), cant_objetos_inicial)

                # Probar que no existe un objeto con precio inválido
                with self.assertRaises((Producto.DoesNotExist, ValidationError)):
                    Producto.objects.get(precio=caso)

    def test_duplicado(self):
        """La aplicacion debe rechazar el registro de un producto
        que ya fue registrado antes."""
        # Registrar un producto
        imagen_producto = self.imagenes_dir / 'humitas.jpg'
        with open(imagen_producto, 'rb') as fh_imagen:
            datos_producto = {
                'nombre': 'Humitas',
                'descripcion': 'Humitas con albahaca',
                'precio': 2700,
                'imagen': fh_imagen,
            }

            respuesta = self.client.post(
                reverse("registrar_producto"),
                datos_producto,
            )

            # Probar si la aplicación indica que POST tuvo exito en la respuesta
            self.assertEqual(respuesta.status_code, 302)
            cant_objetos_inicial = Producto.objects.count()

            # El nuevo producto se debe rechazar si ya existe un producto
            # con el mismo nombre. Se cambian algunos datos para ver si
            # se registra el nuevo producto.
            datos_producto = {
                'nombre': 'Humitas',
                'descripcion': 'Humitas con cebolla',
                'precio': 999000,
                'imagen': fh_imagen,
            }


            # Intentar registrar la respuesta con otro request.
            respuesta = self.client.post(
                reverse("registrar_producto"),
                datos_producto,
            )

        # Probar que no se hayan creado ni eliminado productos en la BD
        self.assertEqual(Producto.objects.count(), cant_objetos_inicial)

        # Probar que no existe un objeto con los nuevos datos
        with self.assertRaises(Producto.DoesNotExist):
            Producto.objects.get(descripcion='Humitas con cebolla')
            Producto.objects.get(precio=999000)
