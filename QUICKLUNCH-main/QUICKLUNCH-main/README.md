# QuickLunch: Módulo de Menú

QuickLunch es un sistema web desarrollado con Django y Python para la gestión de productos y menús de un servicio de alimentación. Permite registrar, consultar y administrar productos, utilizando una base de datos relacional (MySQL/MariaDB) y una interfaz sencilla e intuitiva.

## Instalación del entorno Python

1. Clona el repositorio con Git:

```
git clone https://github.com/Yokoperron/QUICKLUNCH.git
```

2. Ingresa a la carpeta del proyecto donde se encuentra el archivo `manage.py`:

```
cd QUICKLUNCH/QUICKLUNCH-main
```

Si la carpeta descargada tiene otro nombre, ingresa a la carpeta que contiene `manage.py`.

3. Crea un ambiente virtual de Python:

```
python -m venv .venv
```

O si usas Windows:

```
py -m venv .venv
```

4. Activa el entorno virtual:

```
.venv\Scripts\activate
```

5. Instala los módulos requeridos:

```
pip install -r requirements.txt
```

## Configuración de la base de datos

Inicia MySQL o MariaDB desde XAMPP o desde el servicio que tengas instalado.

Abre CMD o PowerShell desde la carpeta principal del proyecto, donde se encuentra `manage.py`.

Los archivos SQL se encuentran en la carpeta `Database/`.

6. Ejecuta el primer archivo SQL para crear la base de datos y el usuario:

```
mysql -u root -p < Database/01_base_datos.sql
```

Si utilizas XAMPP con root sin contraseña, puedes ejecutar:

```
mysql -u root < Database/01_base_datos.sql
```

Si Windows no reconoce el comando `mysql`, puedes importar `Database/01_base_datos.sql` desde phpMyAdmin, usando la opción **Importar**.

Este archivo crea la base de datos `QUICKLUNCHBD` y el usuario `quicklunch` con la contraseña `QuickLunch#BD2026`. También le da permisos sobre la base de pruebas que Django usa al ejecutar los tests.

7. Abre el archivo `QUICKLUNCH/settings.py` y configura la conexión con los mismos datos creados por el script:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'QUICKLUNCHBD',
        'USER': 'quicklunch',
        'PASSWORD': 'QuickLunch#BD2026',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

Si tu servidor MySQL/MariaDB utiliza otro puerto, cambia el valor de `PORT` por el puerto configurado en tu equipo.

8. Ejecuta las migraciones para crear las tablas:

```
python manage.py migrate
```

9. Ejecuta el segundo archivo SQL para agregar los datos de ejemplo:

```
mysql -u quicklunch -p QUICKLUNCHBD < Database/02_datos_iniciales.sql
```

Cuando lo solicite, ingresa la contraseña `QuickLunch#BD2026`.

Si no tienes disponible el comando `mysql`, puedes importar `Database/02_datos_iniciales.sql` desde phpMyAdmin, seleccionando primero la base de datos `QUICKLUNCHBD`.

Este archivo agrega dos usuarios de prueba, ocho productos y un menú inicial con tres productos asociados. Los productos utilizan imágenes guardadas en la carpeta `media/productos/`.

**Importante:** los pasos anteriores son para instalar el proyecto desde cero usando los scripts SQL incluidos. No ejecutes los scripts sobre una base de datos que ya contiene los datos del proyecto, porque puedes duplicar registros.

## Configuración utilizada en el equipo de desarrollo

En el equipo donde se desarrolló y probó la aplicación, el archivo `QUICKLUNCH/settings.py` utiliza esta conexión local:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'quicklunch',
        'USER': 'root',
        'PASSWORD': '1234',
        'HOST': '127.0.0.1',
        'PORT': '3307',
    }
}
```

Esta configuración corresponde a la base de datos local `quicklunch`. Para utilizarla en otro equipo, debes tener creada esa base de datos y configurar el usuario, contraseña y puerto según tu instalación. Para una instalación nueva, utiliza los scripts SQL y la configuración del paso 7.

La conexión de esta instalación fue comprobada desde Django. También se verificó que existen las tablas principales y que la base de datos contiene ocho productos, un menú y tres productos asociados. La tabla de historial se encuentra vacía inicialmente.

## Ejecutar la aplicación

10. Inicia el servidor de Django:

```
python manage.py runserver
```

11. Abre el navegador e ingresa a:

```
http://127.0.0.1:8000/
```

12. Para ingresar al panel de administración utiliza:

```
http://127.0.0.1:8000/admin/
```

## Usuarios y contraseñas

El archivo `Database/02_datos_iniciales.sql` incluye dos usuarios de prueba:

| Usuario | Contraseña |
|---|---|
| `admin` | `Admin#QL2026` |
| `operador` | `Operador#QL2026` |

El usuario `admin` tiene permisos de administrador. El usuario `operador` es una cuenta de prueba con permisos de personal del sistema.

Si necesitas cambiar la contraseña de un usuario, puedes utilizar:

```
python manage.py changepassword admin
```

También puedes crear otro usuario administrador con:

```
python manage.py createsuperuser
```

## Ejecutar las pruebas

13. Para ejecutar las pruebas del proyecto utiliza:

```
python manage.py test catalogo
```

14. Para mostrar más detalles durante la ejecución:

```
python manage.py test catalogo -v 2
```

Las pruebas se encuentran en el archivo `catalogo/tests.py` (clase `MenuTests`). Django las ejecuta en una base de datos aparte (`test_QUICKLUNCHBD`) que crea y elimina automáticamente, por lo que no afectan los datos reales. Las pruebas inician sesión con un usuario de personal creado solo para la prueba.

| Prueba | Qué verifica |
|---|---|
| `test_registrar_producto` | Se registra el producto con sus datos y su imagen. |
| `test_editar_producto` | Se actualizan los datos del producto y queda registro en el historial. |
| `test_habilitar_producto` | Un producto deshabilitado pasa a habilitado. |
| `test_deshabilitar_producto` | Un producto habilitado pasa a deshabilitado. |
| `test_precio_invalido` | Un precio negativo se rechaza y no se crea el producto. |
| `test_duplicado` | Un nombre repetido se rechaza y no se crea el producto. |
| `test_registrar_requiere_staff` | Sin iniciar sesión no se puede registrar productos. |

## Estructura del proyecto

```
QUICKLUNCH-main/
│
├── QUICKLUNCH/
│   ├── settings.py
│   ├── urls.py
│   └── ...
├── catalogo/
│   ├── models.py
│   ├── views.py
│   ├── tests.py
│   └── ...
├── Database/
│   ├── 01_base_datos.sql
│   └── 02_datos_iniciales.sql
├── imagenes_prueba/
├── media/
│   └── productos/
├── manage.py
├── requirements.txt
└── README.md
```

## Consideraciones

- MySQL o MariaDB debe estar iniciado antes de ejecutar la aplicación.
- Los archivos SQL deben ejecutarse en el orden indicado.
- Las migraciones deben realizarse antes de importar los datos iniciales.
- Los comandos deben ejecutarse desde la carpeta principal del proyecto, donde se encuentra `manage.py`.
- El entorno virtual debe estar activado para ejecutar los comandos de Django.
- La configuración de `settings.py` debe coincidir con el nombre de la base de datos, usuario, contraseña, host y puerto utilizados.
- No importes los datos iniciales más de una vez sobre la misma base de datos.
- Las imágenes de los productos deben mantenerse dentro de `media/productos/`.
- Las credenciales y contraseñas indicadas son para pruebas y desarrollo. Para publicar el sistema, deben cambiarse y no deben compartirse.
