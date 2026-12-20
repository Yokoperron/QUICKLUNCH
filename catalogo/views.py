import logging
from datetime import date

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.db import DatabaseError, IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from functools import wraps

from .forms import MenuForm, ProductoForm
from .models import Historial, Menu, MenuProducto, Producto

logger = logging.getLogger(__name__)


def rol_requerido(*roles):
    """Restringe una vista a usuarios autenticados con un rol permitido.

    El rol administrador se identifica mediante ``is_staff``. Los usuarios
    autenticados que no son staff se consideran trabajadores.
    """
    def decorador(vista):
        @wraps(vista)
        def envoltura(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(
                    request.get_full_path(), "/acceso-admin/"
                )

            rol_usuario = (
                "administrador" if request.user.is_staff else "trabajador"
            )
            if rol_usuario not in roles:
                messages.error(
                    request,
                    "No tienes permisos para realizar esta operación.",
                )
                return redirect("producto_lista")
            return vista(request, *args, **kwargs)
        return envoltura
    return decorador


def registrar_historial(request, accion, descripcion):
    """Registra el usuario, la acción y la descripción de una operación."""
    Historial.objects.create(
        usuario=request.user.username,
        accion=accion,
        descripcion=descripcion,
    )


def _error_guardado(request):
    """Informa que la operación no pudo completarse y fue revertida."""
    messages.error(
        request,
        "No se pudo completar la operación. No se guardaron cambios. Inténtalo nuevamente.",
    )


def _eliminar_archivo_imagen(imagen):
    """Elimina un archivo de imagen huérfano sin interrumpir la respuesta."""
    if not imagen or not imagen.name:
        return
    _eliminar_archivo_por_nombre(imagen.storage, imagen.name)


def _eliminar_archivo_por_nombre(storage, nombre):
    """Elimina un archivo anterior mediante el almacenamiento configurado."""
    try:
        storage.delete(nombre)
    except Exception:
        logger.exception(
            "No se pudo eliminar el archivo de imagen %s.", nombre
        )


# REGISTRAR PRODUCTOS
@rol_requerido("administrador")
def registrar_producto(request):
    if request.method == "POST":
        formulario = ProductoForm(request.POST, request.FILES)

        if formulario.is_valid():
            producto = formulario.save(commit=False)
            imagen_nueva = None
            try:
                with transaction.atomic():
                    producto.save()
                    if producto.imagen and producto.imagen.name:
                        imagen_nueva = producto.imagen.name
                    registrar_historial(
                        request,
                        "Crear",
                        f"Producto registrado: {producto.nombre}",
                    )
            except DatabaseError:
                if producto.imagen and producto.imagen.name:
                    _eliminar_archivo_imagen(producto.imagen)
                logger.exception(
                    "Error de base de datos al registrar un producto."
                )
                _error_guardado(request)
            else:
                messages.success(
                    request, "Producto registrado correctamente."
                )
                return redirect("producto_lista")
    else:
        formulario = ProductoForm()

    return render(request, "producto_form.html", {"formulario": formulario})


# LISTA DE PRODUCTOS
def producto_lista(request):
    busqueda = request.GET.get("buscar", "").strip()
    fecha = request.GET.get("fecha")

    try:
        fecha_seleccionada = (
            date.fromisoformat(fecha) if fecha else date.today()
        )
    except (TypeError, ValueError):
        fecha_seleccionada = date.today()

    menu = Menu.objects.filter(fecha=fecha_seleccionada).first()
    productos_menu = []
    if menu:
        productos_menu = menu.productos.select_related("producto").filter(
            producto__activo=True
        )

    # Los administradores pueden consultar inactivos; los demás solo activos.
    productos = (
        Producto.objects.all()
        if request.user.is_authenticated and request.user.is_staff
        else Producto.objects.filter(activo=True)
    )
    if busqueda:
        productos = productos.filter(nombre__icontains=busqueda)

    return render(
        request,
        "producto_lista.html",
        {
            "productos_activos": productos.filter(activo=True),
            "productos_inactivos": productos.filter(activo=False),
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
        formulario = ProductoForm(
            request.POST, request.FILES, instance=producto
        )
        if formulario.is_valid():
            imagen_anterior = producto.imagen.name if producto.imagen else None
            producto_actualizado = formulario.save(commit=False)
            imagen_nueva = None
            try:
                with transaction.atomic():
                    producto_actualizado.save()
                    if producto_actualizado.imagen:
                        imagen_nueva = producto_actualizado.imagen.name
                    registrar_historial(
                        request,
                        "Editar",
                        f"Producto actualizado: {producto_actualizado.nombre}",
                    )
            except DatabaseError:
                nombre_imagen_fallida = (
                    producto_actualizado.imagen.name
                    if producto_actualizado.imagen
                    else None
                )
                if (
                    nombre_imagen_fallida
                    and nombre_imagen_fallida != imagen_anterior
                ):
                    _eliminar_archivo_imagen(producto_actualizado.imagen)
                logger.exception(
                    "Error de base de datos al editar un producto."
                )
                _error_guardado(request)
            else:
                # El archivo anterior se elimina solo después de confirmar
                # el guardado de la nueva imagen y del historial.
                if (
                    imagen_anterior
                    and imagen_nueva
                    and imagen_nueva != imagen_anterior
                ):
                    _eliminar_archivo_por_nombre(
                        producto._meta.get_field("imagen").storage,
                        imagen_anterior,
                    )
                messages.success(
                    request, "Producto actualizado correctamente."
                )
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
    cambio_realizado = False
    try:
        with transaction.atomic():
            producto = get_object_or_404(
                Producto.objects.select_for_update(), id=id
            )
            if producto.activo:
                producto.activo = False
                producto.save(update_fields=["activo", "fecha_actualizacion"])
                registrar_historial(
                    request,
                    "Deshabilitar",
                    f"Producto deshabilitado: {producto.nombre}",
                )
                cambio_realizado = True
    except DatabaseError:
        logger.exception(
            "Error de base de datos al deshabilitar un producto."
        )
        _error_guardado(request)
    else:
        if cambio_realizado:
            messages.success(request, "Producto deshabilitado correctamente.")
        else:
            messages.info(request, "El producto ya estaba deshabilitado.")
    return redirect("producto_lista")


# HABILITAR PRODUCTO
@rol_requerido("administrador")
@require_POST
def habilitar_producto(request, id):
    cambio_realizado = False
    try:
        with transaction.atomic():
            producto = get_object_or_404(
                Producto.objects.select_for_update(), id=id
            )
            if not producto.activo:
                producto.activo = True
                producto.save(update_fields=["activo", "fecha_actualizacion"])
                registrar_historial(
                    request,
                    "Habilitar",
                    f"Producto habilitado: {producto.nombre}",
                )
                cambio_realizado = True
    except DatabaseError:
        logger.exception("Error de base de datos al habilitar un producto.")
        _error_guardado(request)
    else:
        if cambio_realizado:
            messages.success(request, "Producto habilitado correctamente.")
        else:
            messages.info(request, "El producto ya estaba habilitado.")
    return redirect("producto_lista")


# CREAR MENÚ
@rol_requerido("administrador")
def crear_menu(request):
    if request.method == "POST":
        formulario = MenuForm(request.POST)
        if formulario.is_valid():
            try:
                with transaction.atomic():
                    menu = Menu.objects.create(
                        fecha=formulario.cleaned_data["fecha"]
                    )

                    ids_productos = [
                        producto.pk
                        for producto in formulario.cleaned_data["productos"]
                    ]
                    productos_actuales = list(
                        Producto.objects.select_for_update()
                        .filter(pk__in=ids_productos)
                        .order_by("pk")
                    )
                    activos = [
                        producto for producto in productos_actuales
                        if producto.activo
                    ]
                    if len(activos) != len(set(ids_productos)):
                        raise ValueError(
                            "Uno o más productos fueron deshabilitados. Actualiza la página e inténtalo nuevamente."
                        )

                    MenuProducto.objects.bulk_create([
                        MenuProducto(menu=menu, producto=producto)
                        for producto in activos
                    ])
                    registrar_historial(
                        request,
                        "Crear",
                        f"Menú creado para la fecha: {menu.fecha}",
                    )
            except ValueError as error:
                messages.error(request, str(error))
            except IntegrityError:
                logger.exception(
                    "Conflicto de integridad al crear un menú."
                )
                messages.error(
                    request,
                    "No se pudo crear el menú porque la fecha o los productos ya fueron registrados.",
                )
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
    try:
        with transaction.atomic():
            menu = get_object_or_404(
                Menu.objects.select_for_update(), id=id
            )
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
    return render(
        request, "historial.html", {"historial": historial}
    )
