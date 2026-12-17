from datetime import date
from functools import wraps

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db import transaction
from django.http import HttpRequest, HttpResponseForbidden
from django.contrib.auth.views import LoginView, LogoutView

from .forms import ProductoForm, MenuForm
from .models import *


def registrar_historial(request, accion, descripcion):
    Historial.objects.create(
        usuario=request.user.username,
        accion=accion,
        descripcion=descripcion
    )

###### CONTROL DE ACCESO ######

class Logout(LogoutView):
    http_method_names = ['post', 'options']

class Login(LoginView):
    http_method_names = ['get', 'post', 'options']
    template_name = 'registration/login.html'


def rol_requerido(*roles_permitidos):
    """Decorador para implementar control de acceso por rol.

    Sesiones no autenticadas son redirigidas a la pantalla de login.

    Usuarios con roles no permitidos reciben HTTP Forbidden como respuesta.

    Esta función usa el patron estándar para implementar
    decoradores que aceptan argumentos.

    Cuando se crea el siguiente código:

    ```
    @rol_requerido('Trabajador')
    def vista(request):
        ...
    ```

    Python internamente hace esto:

    `vista = rol_requerido('Trabajador')(vista)`

    Args:
        roles_permitidos:
            Roles que tienen acceso a la vista.
    """
    def decorador(vista):
        @wraps(vista)
        def vista_decorada(request: HttpRequest, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if request.user.rol in roles_permitidos:
                return vista(request, *args, **kwargs)

            return HttpResponseForbidden()

        return vista_decorada
    return decorador

ROLES = Usuario.Roles

###### REGISTRAR PRODUCTOS ######

@rol_requerido(ROLES.ADMINISTRACION)
def registrar_producto(request):
    if request.method == 'POST':
        formulario = ProductoForm(request.POST, request.FILES)

        if formulario.is_valid():
            producto = formulario.save()

            registrar_historial(
                request,
                'Crear',
                f'Producto registrado: {producto.nombre}'
            )

            messages.success(
                request,
                'Producto registrado correctamente.'
            )

            return redirect('producto_lista')

    else:
        formulario = ProductoForm()

    return render(
        request,
        'producto_form.html',
        {'formulario': formulario}
    )


######  LISTA DE PRODUCTOS ######

@rol_requerido(ROLES.ADMINISTRACION, ROLES.TRABAJADOR)
def producto_lista(request):

    busqueda = request.GET.get('buscar', '')
    fecha = request.GET.get('fecha')

    # CONSULTAR MENU POR FECHA
    if fecha:
        try:
            fecha_seleccionada = date.fromisoformat(fecha)
        except ValueError:
            fecha_seleccionada = date.today()
    else:
        fecha_seleccionada = date.today()

    menu = Menu.objects.filter(
        fecha=fecha_seleccionada
    ).first()

    productos_menu = []

    if menu:
        productos_menu = menu.productos.select_related(
            'producto'
        ).filter(producto__activo=True)

    # LISTAR PRODUCTOS DEL CATALOGO
    if request.user.rol == ROLES.ADMINISTRACION:
        productos = Producto.objects.all()
    else:
        productos = Producto.objects.filter(activo=True)

    # FILTRO DE BUSQUEDA
    if busqueda:
        productos = productos.filter(nombre__icontains=busqueda)

    # SEPARAR PRODUCTOS ACTIVOS E INACTIVOS
    productos_activos = productos.filter(activo=True)
    productos_inactivos = productos.filter(activo=False)

    return render(
        request,
        'producto_lista.html',
        {
            'productos_activos': productos_activos,
            'productos_inactivos': productos_inactivos,
            'busqueda': busqueda,
            'fecha': fecha_seleccionada,
            'menu': menu,
            'productos_menu': productos_menu
        }
    )

######  EDITAR PRODUCTO ######

@rol_requerido(ROLES.ADMINISTRACION)
def editar_producto(request, id):

    producto = get_object_or_404(Producto, id=id)

    if request.method == 'POST':
        formulario = ProductoForm(request.POST, request.FILES, instance=producto)

        if formulario.is_valid():
            producto = formulario.save()

            registrar_historial(
                request,
                'Editar',
                f'Producto actualizado: {producto.nombre}'
            )

            messages.success(
                request,
                'Producto actualizado correctamente.'
            )

            return redirect('producto_lista')

    else:
        formulario = ProductoForm(instance=producto)

    return render(
        request,
        'producto_form.html',
        {'formulario': formulario, 'producto': producto}
    )

######  DESHABILITAR PRODUCTO ######
@rol_requerido(ROLES.ADMINISTRACION)
@require_POST
def deshabilitar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)

    producto.activo = False
    producto.save()
    registrar_historial(
        request,
        'Deshabilitar',
        f'Producto deshabilitado: {producto.nombre}'
    )

    messages.success(
        request,
        'Producto deshabilitado correctamente.'
    )

    return redirect('producto_lista')


######  HABILITAR PRODUCTO ######

@rol_requerido(ROLES.ADMINISTRACION)
@require_POST
def habilitar_producto(request, id):
    producto = get_object_or_404(Producto, id=id)

    producto.activo = True
    producto.save()
    registrar_historial(
        request,
        'Habilitar',
        f'Producto habilitado: {producto.nombre}'
    )

    messages.success(
        request,
        'Producto habilitado correctamente.'
    )

    return redirect('producto_lista')

####CREAR MENU######

@rol_requerido(ROLES.ADMINISTRACION)
def crear_menu(request):

    if request.method == 'POST':
        formulario = MenuForm(request.POST)

        if formulario.is_valid():

            with transaction.atomic():

                menu = Menu.objects.create(fecha=formulario.cleaned_data['fecha'])

                productos = formulario.cleaned_data['productos']

                for producto in productos:
                    MenuProducto.objects.create(
                        menu=menu,
                        producto=producto
                    )

            registrar_historial(
                request,
                'Crear',
                f'Menú creado para la fecha: {menu.fecha}'
            )

            messages.success(
                request,
                'Menú creado correctamente.'
            )

            return redirect('lista_menus')

    else:
        formulario = MenuForm()

    return render(
        request,
        'crear_menu.html',
        {'formulario': formulario}
    )

######  LISTAR MENUS ######

@rol_requerido(ROLES.ADMINISTRACION, ROLES.TRABAJADOR)
def lista_menus(request):

    menus = Menu.objects.all().order_by('fecha')

    return render(
        request,
        'lista_menus.html',
        {'menus': menus}
    )



######  ELIMINAR MENU ######

@rol_requerido(ROLES.ADMINISTRACION)
@require_POST
def eliminar_menu(request, id):

    menu = get_object_or_404(Menu, id=id)

    registrar_historial(
        request,
        'Eliminar',
        f'Menú eliminado para la fecha: {menu.fecha}'
    )

    menu.delete()

    messages.success(
        request,
        'Menú eliminado correctamente.'
    )

    return redirect('lista_menus')

######  VER HISTORIAL ######

@rol_requerido(ROLES.ADMINISTRACION)
def ver_historial(request):

    historial = Historial.objects.all().order_by('-fecha')

    return render(
        request,
        'historial.html',
        {'historial': historial}
    )