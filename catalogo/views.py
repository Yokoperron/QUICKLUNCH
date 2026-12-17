import logging
from datetime import date

from django.contrib import messages
from functools import wraps
from django.contrib.auth.views import redirect_to_login
from django.db import DatabaseError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import MenuForm, ProductoForm
from .models import Historial, Menu, MenuProducto, Producto

logger = logging.getLogger(__name__)


def rol_requerido(*roles):
    """Restringe vistas a usuarios autenticados con roles autorizados.

    Administrador se representa con User.is_staff; un usuario autenticado
    sin is_staff corresponde al rol trabajador.
    """
    def decorador(vista):
        @wraps(vista)
        def envoltura(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path(), "/acceso-admin/")
            rol_usuario = "administrador" if request.user.is_staff else "trabajador"
            if rol_usuario not in roles:
                messages.error(request, "No tienes permisos para realizar esta operación.")
                return redirect("producto_lista")
            return vista(request, *args, **kwargs)
        return envoltura
    return decorador


def registrar_historial(request, accion, descripcion):
    """Registra quién realizó una operación y qué cambio efectuó."""
    Historial.objects.create(
        usuario=request.user.username,
        accion=accion,
        descripcion=descripcion,
    )


def _error_guardado(request):
    """Muestra un mensaje controlado cuando falla una operación de base de datos."""
    messages.error(
        request,
        "No se pudo completar la operación. No se guardaron cambios. Inténtalo nuevamente.",
    )


# REGISTRAR PRODUCTOS
@rol_requerido("administrador")
def registrar_producto(request):
    if request.method == "POST":
        formulario = ProductoForm(request.POST, request.FILES)

        if formulario.is_valid():
            try:
                # El producto y su historial se guardan como una sola operación.
                with transaction.atomic():
                    producto = formulario.save()
                    registrar_historial(
                        request,
                        "Crear",
                        f"Producto registrado: {producto.nombre}",
                    )
            except DatabaseError:
                logger.exception("Error de base de datos al registrar un producto.")
                _error_guardado(request)
            else:
                messages.success(request, "Producto registrado correctamente.")
                return redirect("producto_lista")
    else:
        formulario = ProductoForm()

    return render(request, "producto_form.html", {"formulario": formulario})


# LISTA DE PRODUCTOS
def producto_lista(request):
    busqueda = request.GET.get("buscar", "")
    fecha = request.GET.get("fecha")

    try:
        fecha_seleccionada = date.fromisoformat(fecha) if fecha else date.today()
    except ValueError:
        fecha_seleccionada = date.today()

    menu = Menu.objects.filter(fecha=fecha_seleccionada).first()
    productos_menu = []

    if menu:
        productos_menu = menu.productos.select_related("producto").filter(
            producto__activo=True
        )

    # Los usuarios normales solo ven productos activos.
    productos = (
        Producto.objects.all()
        if request.user.is_staff
        else Producto.objects.filter(activo=True)
    )

    if busqueda:
        productos = productos.filter(nombre__icontains=busqueda)

    productos_activos = productos.filter(activo=True)
    productos_inactivos = productos.filter(activo=False)

    return render(
        request,
        "producto_lista.html",
        {
            "productos_activos": productos_activos,
            "productos_inactivos": productos_inactivos,
            "busqueda": busqueda,
            "fecha": fecha_seleccionada,
            "menu": menu,
            "productos_menu": productos_menu,
        },
    )


# EDITAR PRODUCTO
@rol_requerido("administrador")
def editar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)

    if request.method == "POST":
        formulario = ProductoForm(request.POST, request.FILES, instance=producto)

        if formulario.is_valid():
            try:
                with transaction.atomic():
                    producto = formulario.save()
                    registrar_historial(
                        request,
                        "Editar",
                        f"Producto actualizado: {producto.nombre}",
                    )
            except DatabaseError:
                logger.exception("Error de base de datos al editar un producto.")
                _error_guardado(request)
            else:
                messages.success(request, "Producto actualizado correctamente.")
                return redirect("producto_lista")
    else:
        formulario = ProductoForm(instance=producto)

    return render(
        request,
        "producto_form.html",
        {"formulario": formulario, "producto": producto},
    )


# DESHABILITAR PRODUCTO
@rol_requerido("administrador")
@require_POST
def deshabilitar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)

    try:
        with transaction.atomic():
            producto.activo = False
            producto.save(update_fields=["activo", "fecha_actualizacion"])
            registrar_historial(
                request,
                "Deshabilitar",
                f"Producto deshabilitado: {producto.nombre}",
            )
    except DatabaseError:
        logger.exception("Error de base de datos al deshabilitar un producto.")
        _error_guardado(request)
    else:
        messages.success(request, "Producto deshabilitado correctamente.")

    return redirect("producto_lista")


# HABILITAR PRODUCTO
@rol_requerido("administrador")
@require_POST
def habilitar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)

    try:
        with transaction.atomic():
            producto.activo = True
            producto.save(update_fields=["activo", "fecha_actualizacion"])
            registrar_historial(
                request,
                "Habilitar",
                f"Producto habilitado: {producto.nombre}",
            )
    except DatabaseError:
        logger.exception("Error de base de datos al habilitar un producto.")
        _error_guardado(request)
    else:
        messages.success(request, "Producto habilitado correctamente.")

    return redirect("producto_lista")


# CREAR MENÚ
@rol_requerido("administrador")
def crear_menu(request):
    if request.method == "POST":
        formulario = MenuForm(request.POST)

        if formulario.is_valid():
            try:
                # Menú, relaciones e historial deben confirmarse juntos.
                with transaction.atomic():
                    menu = Menu.objects.create(
                        fecha=formulario.cleaned_data["fecha"]
                    )

                    productos = formulario.cleaned_data["productos"]
                    for producto in productos:
                        # Revalidación en servidor por si el producto cambió
                        # después de que se cargó el formulario.
                        producto_actual = Producto.objects.select_for_update().get(
                            pk=producto.pk
                        )
                        if not producto_actual.activo:
                            raise ValueError(
                                "Uno de los productos seleccionados está deshabilitado."
                            )

                        MenuProducto.objects.create(
                            menu=menu,
                            producto=producto_actual,
                        )

                    registrar_historial(
                        request,
                        "Crear",
                        f"Menú creado para la fecha: {menu.fecha}",
                    )
            except ValueError as error:
                messages.error(request, str(error))
            except DatabaseError:
                logger.exception("Error de base de datos al crear un menú.")
                _error_guardado(request)
            else:
                messages.success(request, "Menú creado correctamente.")
                return redirect("lista_menus")
    else:
        formulario = MenuForm()

    return render(request, "crear_menu.html", {"formulario": formulario})


# LISTAR MENÚS
def lista_menus(request):
    menus = Menu.objects.all().order_by("fecha")
    return render(request, "lista_menus.html", {"menus": menus})


# ELIMINAR MENÚ
@rol_requerido("administrador")
@require_POST
def eliminar_menu(request, id):
    menu = get_object_or_404(Menu, id=id)

    try:
        with transaction.atomic():
            fecha_menu = menu.fecha
            registrar_historial(
                request,
                "Eliminar",
                f"Menú eliminado para la fecha: {fecha_menu}",
            )
            menu.delete()
    except DatabaseError:
        logger.exception("Error de base de datos al eliminar un menú.")
        _error_guardado(request)
    else:
        messages.success(request, "Menú eliminado correctamente.")

    return redirect("lista_menus")


# VER HISTORIAL
@rol_requerido("administrador")
def ver_historial(request):
    historial = Historial.objects.all().order_by("-fecha")
    return render(request, "historial.html", {"historial": historial})
