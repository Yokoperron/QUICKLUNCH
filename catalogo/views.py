from datetime import date

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from django.db import transaction
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponseForbidden

from .forms import ProductoForm, MenuForm
from .models import *


def registrar_historial(request, accion, descripcion):
    Historial.objects.create(
        usuario=request.user.username,
        accion=accion,
        descripcion=descripcion
    )

###### CONTROL DE ACCESO ######

def rol_requerido(*roles_permitidos):
    def decorador(vista):
        def vista_decorada(request: HttpRequest, *args, **kwargs):
            if request.user.rol not in roles_permitidos:
                return HttpResponseForbidden()

            return vista(request, *args, **kwargs)

        return vista_decorada
    return decorador


###### REGISTRAR PRODUCTOS ######

@staff_member_required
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
    if request.user.is_staff:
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

@staff_member_required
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
@staff_member_required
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

@staff_member_required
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

@staff_member_required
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

@login_required
def lista_menus(request):

    menus = Menu.objects.all().order_by('fecha')

    return render(
        request,
        'lista_menus.html',
        {'menus': menus}
    )



######  ELIMINAR MENU ######

@staff_member_required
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

@staff_member_required
def ver_historial(request):

    historial = Historial.objects.all().order_by('-fecha')

    return render(
        request,
        'historial.html',
        {'historial': historial}
    )