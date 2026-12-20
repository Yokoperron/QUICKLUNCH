
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth.models import User
from django.db import DatabaseError
from django.test import TestCase
from django.urls import reverse

from .models import Historial, Menu, MenuProducto, Producto


class QuickLunchTests(TestCase):
    """Pruebas funcionales de productos, menús, permisos e historial."""

    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin_test",
            password="PruebaSegura123!",
            is_staff=True,
        )

        self.trabajador = User.objects.create_user(
            username="trabajador_test",
            password="PruebaSegura123!",
            is_staff=False,
        )

        self.producto = Producto.objects.create(
            nombre="Empanada de pino",
            descripcion="Empanada de prueba",
            precio=Decimal("2500.00"),
            activo=True,
        )

    # =====================================================
    # AT06: HABILITAR Y DESHABILITAR PRODUCTOS
    # =====================================================

    def test_deshabilitar_producto(self):
        """El administrador puede deshabilitar un producto."""
        self.client.force_login(self.admin)

        respuesta = self.client.post(
            reverse(
                "deshabilitar_producto",
                kwargs={"id": self.producto.pk},
            )
        )

        self.assertEqual(respuesta.status_code, 302)

        self.producto.refresh_from_db()
        self.assertFalse(self.producto.activo)

        historial = Historial.objects.filter(
            accion="Deshabilitar",
            usuario=self.admin.username,
        )

        self.assertEqual(historial.count(), 1)
        self.assertIn(
            self.producto.nombre,
            historial.first().descripcion,
        )

    def test_habilitar_producto(self):
        """El administrador puede habilitar un producto."""
        self.producto.activo = False
        self.producto.save(update_fields=["activo"])

        self.client.force_login(self.admin)

        respuesta = self.client.post(
            reverse(
                "habilitar_producto",
                kwargs={"id": self.producto.pk},
            )
        )

        self.assertEqual(respuesta.status_code, 302)

        self.producto.refresh_from_db()
        self.assertTrue(self.producto.activo)

        historial = Historial.objects.filter(
            accion="Habilitar",
            usuario=self.admin.username,
        )

        self.assertEqual(historial.count(), 1)
        self.assertIn(
            self.producto.nombre,
            historial.first().descripcion,
        )

    # =====================================================
    # RT02 / RN07: PERMISOS Y AUTORIZACIONES
    # =====================================================

    def test_trabajador_no_puede_deshabilitar_producto(self):
        """Un trabajador no puede deshabilitar productos."""
        self.client.force_login(self.trabajador)

        respuesta = self.client.post(
            reverse(
                "deshabilitar_producto",
                kwargs={"id": self.producto.pk},
            )
        )

        self.assertEqual(respuesta.status_code, 302)

        self.producto.refresh_from_db()
        self.assertTrue(self.producto.activo)

        self.assertFalse(
            Historial.objects.filter(
                accion="Deshabilitar"
            ).exists()
        )

    def test_trabajador_no_puede_habilitar_producto(self):
        """Un trabajador no puede habilitar productos."""
        self.producto.activo = False
        self.producto.save(update_fields=["activo"])

        self.client.force_login(self.trabajador)

        respuesta = self.client.post(
            reverse(
                "habilitar_producto",
                kwargs={"id": self.producto.pk},
            )
        )

        self.assertEqual(respuesta.status_code, 302)

        self.producto.refresh_from_db()
        self.assertFalse(self.producto.activo)

        self.assertFalse(
            Historial.objects.filter(
                accion="Habilitar"
            ).exists()
        )

    def test_trabajador_no_puede_registrar_producto(self):
        """Un trabajador no puede acceder al registro administrativo."""
        self.client.force_login(self.trabajador)

        respuesta = self.client.get(
            reverse("registrar_producto")
        )

        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(Producto.objects.count(), 1)

    def test_trabajador_no_puede_editar_producto(self):
        """Un trabajador no puede editar productos."""
        self.client.force_login(self.trabajador)

        respuesta = self.client.get(
            reverse(
                "editar_producto",
                kwargs={"id": self.producto.pk},
            )
        )

        self.assertEqual(respuesta.status_code, 302)

        self.producto.refresh_from_db()
        self.assertEqual(
            self.producto.nombre,
            "Empanada de pino",
        )

    def test_trabajador_no_puede_ver_historial(self):
        """Un trabajador no puede consultar el historial."""
        self.client.force_login(self.trabajador)

        respuesta = self.client.get(
            reverse("ver_historial")
        )

        self.assertEqual(respuesta.status_code, 302)

    def test_usuario_anonimo_no_puede_registrar_producto(self):
        """Un usuario sin sesión debe ir al inicio de sesión."""
        respuesta = self.client.get(
            reverse("registrar_producto")
        )

        self.assertEqual(respuesta.status_code, 302)
        self.assertIn("/acceso-admin/", respuesta.url)

    # =====================================================
    # AT02 / RN08: TRANSACCIONES Y ATOMICIDAD
    # =====================================================

    @patch(
        "catalogo.views.registrar_historial",
        side_effect=DatabaseError("Fallo simulado"),
    )
    def test_error_historial_revierte_deshabilitacion(
        self,
        historial_mock,
    ):
        """Si falla el historial, se revierte la deshabilitación."""
        self.client.force_login(self.admin)

        respuesta = self.client.post(
            reverse(
                "deshabilitar_producto",
                kwargs={"id": self.producto.pk},
            )
        )

        self.assertEqual(respuesta.status_code, 302)

        self.producto.refresh_from_db()
        self.assertTrue(self.producto.activo)

        historial_mock.assert_called_once()

    @patch(
        "catalogo.views.registrar_historial",
        side_effect=DatabaseError("Fallo simulado"),
    )
    def test_error_historial_revierte_habilitacion(
        self,
        historial_mock,
    ):
        """Si falla el historial, se revierte la habilitación."""
        self.producto.activo = False
        self.producto.save(update_fields=["activo"])

        self.client.force_login(self.admin)

        respuesta = self.client.post(
            reverse(
                "habilitar_producto",
                kwargs={"id": self.producto.pk},
            )
        )

        self.assertEqual(respuesta.status_code, 302)

        self.producto.refresh_from_db()
        self.assertFalse(self.producto.activo)

        historial_mock.assert_called_once()

    # =====================================================
    # REGISTRO Y EDICIÓN DE PRODUCTOS
    # =====================================================

    def test_registrar_producto_valido(self):
        """Se registra correctamente un producto sin imagen."""
        self.client.force_login(self.admin)

        respuesta = self.client.post(
            reverse("registrar_producto"),
            {
                "nombre": "Cazuela",
                "descripcion": "Cazuela de vacuno",
                "precio": "4500.00",
            },
        )

        self.assertEqual(respuesta.status_code, 302)

        producto = Producto.objects.get(nombre="Cazuela")

        self.assertEqual(
            producto.descripcion,
            "Cazuela de vacuno",
        )
        self.assertEqual(
            producto.precio,
            Decimal("4500.00"),
        )
        self.assertTrue(producto.activo)

        self.assertTrue(
            Historial.objects.filter(
                accion="Crear",
                descripcion__contains="Cazuela",
            ).exists()
        )

    def test_editar_producto(self):
        """Se editan correctamente los datos de un producto."""
        self.client.force_login(self.admin)

        respuesta = self.client.post(
            reverse(
                "editar_producto",
                kwargs={"id": self.producto.pk},
            ),
            {
                "nombre": "Empanada de queso",
                "descripcion": "Empanada de queso mantecoso",
                "precio": "3000.00",
            },
        )

        self.assertEqual(respuesta.status_code, 302)

        self.producto.refresh_from_db()

        self.assertEqual(
            self.producto.nombre,
            "Empanada de queso",
        )
        self.assertEqual(
            self.producto.descripcion,
            "Empanada de queso mantecoso",
        )
        self.assertEqual(
            self.producto.precio,
            Decimal("3000.00"),
        )

        self.assertTrue(
            Historial.objects.filter(
                accion="Editar",
                descripcion__contains="Empanada de queso",
            ).exists()
        )

    # =====================================================
    # VALIDACIONES DE PRODUCTOS
    # =====================================================

    def test_rechaza_precio_negativo(self):
        """El sistema no permite registrar precios negativos."""
        self.client.force_login(self.admin)

        respuesta = self.client.post(
            reverse("registrar_producto"),
            {
                "nombre": "Producto precio negativo",
                "descripcion": "No debe guardarse",
                "precio": "-100",
            },
        )

        self.assertEqual(respuesta.status_code, 200)

        self.assertFalse(
            Producto.objects.filter(
                nombre="Producto precio negativo"
            ).exists()
        )

    def test_rechaza_nombre_duplicado(self):
        """El sistema no permite nombres de productos repetidos."""
        self.client.force_login(self.admin)

        respuesta = self.client.post(
            reverse("registrar_producto"),
            {
                "nombre": self.producto.nombre,
                "descripcion": "Nombre repetido",
                "precio": "3000.00",
            },
        )

        self.assertEqual(respuesta.status_code, 200)

        self.assertFalse(
            Producto.objects.filter(
                descripcion="Nombre repetido"
            ).exists()
        )

    # =====================================================
    # MENÚS
    # =====================================================

    def test_crear_menu_con_producto_activo(self):
        """Se puede crear un menú con productos activos."""
        self.client.force_login(self.admin)

        respuesta = self.client.post(
            reverse("crear_menu"),
            {
                "fecha": "2030-05-20",
                "productos": [self.producto.pk],
            },
        )

        self.assertEqual(respuesta.status_code, 302)

        menu = Menu.objects.get(fecha="2030-05-20")

        self.assertTrue(
            MenuProducto.objects.filter(
                menu=menu,
                producto=self.producto,
            ).exists()
        )

        self.assertTrue(
            Historial.objects.filter(
                accion="Crear",
                descripcion__contains="2030-05-20",
            ).exists()
        )

    def test_no_permite_agregar_producto_inactivo_al_menu(self):
        """No se pueden agregar productos deshabilitados a un menú."""
        self.producto.activo = False
        self.producto.save(update_fields=["activo"])

        self.client.force_login(self.admin)

        respuesta = self.client.post(
            reverse("crear_menu"),
            {
                "fecha": "2030-05-21",
                "productos": [self.producto.pk],
            },
        )

        self.assertEqual(respuesta.status_code, 200)

        self.assertFalse(
            Menu.objects.filter(
                fecha="2030-05-21"
            ).exists()
        )

    # =====================================================
    # COBERTURA ADICIONAL DE PERMISOS Y VALIDACIONES EV4
    # =====================================================

    def test_trabajador_no_puede_crear_menu(self):
        """Un trabajador no puede crear menús ni dejar historial."""
        self.client.force_login(self.trabajador)
        respuesta = self.client.post(
            reverse("crear_menu"),
            {"fecha": "2030-06-01", "productos": [self.producto.pk]},
        )
        self.assertEqual(respuesta.status_code, 302)
        self.assertFalse(Menu.objects.filter(fecha="2030-06-01").exists())
        self.assertFalse(Historial.objects.filter(accion="Crear").exists())

    def test_trabajador_no_puede_eliminar_menu(self):
        """Un trabajador no puede eliminar un menú existente."""
        menu = Menu.objects.create(fecha="2030-06-02")
        self.client.force_login(self.trabajador)
        respuesta = self.client.post(
            reverse("eliminar_menu", kwargs={"id": menu.pk})
        )
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(Menu.objects.filter(pk=menu.pk).exists())

    def test_trabajador_no_puede_editar_producto_por_post(self):
        """La restricción de edición también se aplica a solicitudes POST."""
        self.client.force_login(self.trabajador)
        respuesta = self.client.post(
            reverse("editar_producto", kwargs={"id": self.producto.pk}),
            {
                "nombre": "Cambio no autorizado",
                "descripcion": "No debe guardarse",
                "precio": "1000.00",
            },
        )
        self.assertEqual(respuesta.status_code, 302)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.nombre, "Empanada de pino")
        self.assertFalse(
            Historial.objects.filter(descripcion__contains="Cambio no autorizado").exists()
        )

    def test_usuario_anonimo_no_puede_crear_menu(self):
        """Una sesión anónima no puede ejecutar la creación de menús."""
        respuesta = self.client.post(
            reverse("crear_menu"),
            {"fecha": "2030-06-03", "productos": [self.producto.pk]},
        )
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn("/acceso-admin/", respuesta.url)
        self.assertFalse(Menu.objects.filter(fecha="2030-06-03").exists())

    def test_rechaza_nombre_vacio(self):
        """No se registra un producto cuyo nombre solo contiene espacios."""
        self.client.force_login(self.admin)
        respuesta = self.client.post(
            reverse("registrar_producto"),
            {"nombre": "   ", "descripcion": "Vacío", "precio": "1000"},
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(Producto.objects.filter(descripcion="Vacío").exists())

    def test_rechaza_nombre_duplicado_sin_distinguir_mayusculas(self):
        """La validación evita duplicados con distinta capitalización."""
        self.client.force_login(self.admin)
        respuesta = self.client.post(
            reverse("registrar_producto"),
            {
                "nombre": "EMPANADA DE PINO",
                "descripcion": "Duplicado por mayúsculas",
                "precio": "2500.00",
            },
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(Producto.objects.filter(nombre__iexact="Empanada de pino").count(), 1)

    def test_rechaza_menu_con_fecha_duplicada(self):
        """No se crea un segundo menú para una fecha ya utilizada."""
        Menu.objects.create(fecha="2030-06-04")
        self.client.force_login(self.admin)
        respuesta = self.client.post(
            reverse("crear_menu"),
            {"fecha": "2030-06-04", "productos": [self.producto.pk]},
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(Menu.objects.filter(fecha="2030-06-04").count(), 1)

    def test_rechaza_menu_sin_productos(self):
        """No se permite publicar un menú vacío."""
        self.client.force_login(self.admin)
        respuesta = self.client.post(
            reverse("crear_menu"),
            {"fecha": "2030-06-05", "productos": []},
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(Menu.objects.filter(fecha="2030-06-05").exists())

    @patch(
        "catalogo.views.registrar_historial",
        side_effect=DatabaseError("Fallo simulado"),
    )
    def test_error_historial_revierte_creacion_menu(self, historial_mock):
        """Un fallo del historial revierte menú y relaciones asociadas."""
        self.client.force_login(self.admin)
        respuesta = self.client.post(
            reverse("crear_menu"),
            {"fecha": "2030-06-06", "productos": [self.producto.pk]},
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(Menu.objects.filter(fecha="2030-06-06").exists())
        self.assertFalse(
            MenuProducto.objects.filter(menu__fecha="2030-06-06").exists()
        )
        historial_mock.assert_called_once()

    @patch(
        "catalogo.views.registrar_historial",
        side_effect=DatabaseError("Fallo simulado"),
    )
    def test_error_historial_revierte_eliminacion_menu(self, historial_mock):
        """Un fallo del historial conserva el menú y sus productos."""
        menu = Menu.objects.create(fecha="2030-06-07")
        MenuProducto.objects.create(menu=menu, producto=self.producto)
        self.client.force_login(self.admin)
        respuesta = self.client.post(
            reverse("eliminar_menu", kwargs={"id": menu.pk})
        )
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(Menu.objects.filter(pk=menu.pk).exists())
        self.assertTrue(
            MenuProducto.objects.filter(menu=menu, producto=self.producto).exists()
        )
        historial_mock.assert_called_once()

    def test_producto_inactivo_no_aparece_en_catalogo_de_trabajador(self):
        """El catálogo público oculta productos deshabilitados."""
        self.producto.activo = False
        self.producto.save(update_fields=["activo"])
        self.client.force_login(self.trabajador)
        respuesta = self.client.get(reverse("producto_lista"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertNotContains(respuesta, "Empanada de pino")

    def test_administrador_puede_ver_producto_inactivo(self):
        """El administrador conserva la consulta de productos inactivos."""
        self.producto.activo = False
        self.producto.save(update_fields=["activo"])
        self.client.force_login(self.admin)
        respuesta = self.client.get(reverse("producto_lista"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Empanada de pino")

    @patch(
        "catalogo.views.registrar_historial",
        side_effect=DatabaseError("Fallo simulado"),
    )
    def test_error_historial_revierte_registro_producto(self, historial_mock):
        """Un fallo del historial revierte el alta del producto."""
        self.client.force_login(self.admin)
        respuesta = self.client.post(
            reverse("registrar_producto"),
            {
                "nombre": "Producto con historial fallido",
                "descripcion": "No debe persistir",
                "precio": "1800.00",
            },
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(
            Producto.objects.filter(nombre="Producto con historial fallido").exists()
        )
        historial_mock.assert_called_once()

    @patch(
        "catalogo.views.registrar_historial",
        side_effect=DatabaseError("Fallo simulado"),
    )
    def test_error_historial_revierte_edicion_producto(self, historial_mock):
        """Un fallo del historial revierte los cambios de edición."""
        self.client.force_login(self.admin)
        respuesta = self.client.post(
            reverse("editar_producto", kwargs={"id": self.producto.pk}),
            {
                "nombre": "Nombre que no debe guardarse",
                "descripcion": "Edición revertida",
                "precio": "9999.00",
            },
        )
        self.assertEqual(respuesta.status_code, 200)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.nombre, "Empanada de pino")
        self.assertEqual(self.producto.precio, Decimal("2500.00"))
        historial_mock.assert_called_once()

    def test_administrador_puede_eliminar_menu(self):
        """El administrador puede eliminar un menú y queda historial."""
        menu = Menu.objects.create(fecha="2030-06-08")
        self.client.force_login(self.admin)
        respuesta = self.client.post(
            reverse("eliminar_menu", kwargs={"id": menu.pk})
        )
        self.assertEqual(respuesta.status_code, 302)
        self.assertFalse(Menu.objects.filter(pk=menu.pk).exists())
        self.assertTrue(
            Historial.objects.filter(
                accion="Eliminar",
                descripcion__contains="2030-06-08",
            ).exists()
        )
