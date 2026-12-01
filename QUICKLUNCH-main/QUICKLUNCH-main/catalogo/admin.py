from django.contrib import admin
from .models import Producto, Menu, MenuProducto, Historial

admin.site.register(Producto)
admin.site.register(Menu)
admin.site.register(MenuProducto)
admin.site.register(Historial)