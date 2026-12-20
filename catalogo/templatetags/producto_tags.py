from django import template

register = template.Library()


@register.filter
def imagen_respaldo(producto):
    """Devuelve una imagen local de respaldo según el nombre del producto."""
    imagenes = {
        "cazuela": "img/productos/cazuela.jpg",
        "chacarero": "img/productos/chacarero.jpg",
        "choripán": "img/productos/choripan_con_platano_con_leche.jpg",
        "empanadas": "img/productos/empanadas.jpg",
        "humitas": "img/productos/humitas.jpg",
        "pastel de choclo": "img/productos/pastel_de_choclo.jpg",
        "terremoto": "img/productos/terremoto.jpg",
    }
    nombre = (getattr(producto, "nombre", "") or "").strip().casefold()
    return imagenes.get(nombre, "img/productos/sin-imagen.svg")
