# QuickLunch — Módulo A: Menús y Productos

Aplicación web Django 4.2 para administrar productos, menús por fecha e historial de cambios.

Sitio desplegado: https://quicklunch.onrender.com

## Requisitos

- Python 3.12 (Django 4.2 admite de 3.8 a 3.12).
- Git.
- Una base de datos, a elegir:
  - **MySQL/MariaDB local** (por ejemplo XAMPP), o
  - **PostgreSQL**, indicada con la variable `DATABASE_URL`.
- Una cuenta de [Cloudinary](https://cloudinary.com) para almacenar las imágenes de los productos.

## 1. Clonar e instalar dependencias

Las dependencias están declaradas en **`requirements.txt`**.

Windows (PowerShell):

```powershell
git clone https://github.com/Yokoperron/QUICKLUNCH.git
cd QUICKLUNCH
py -m venv .venv
.venv\Scripts\activate
py -m pip install --upgrade pip
pip install -r requirements.txt
```

Linux / macOS:

```bash
git clone https://github.com/Yokoperron/QUICKLUNCH.git
cd QUICKLUNCH
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

> En Linux/macOS, `mysqlclient` puede requerir las librerías de desarrollo de MySQL
> (por ejemplo `libmysqlclient-dev` y `pkg-config` en Ubuntu/Debian).

## 2. Configurar variables de entorno

Copia `.env.example` como `.env` y completa los valores:

```powershell
copy .env.example .env      # Windows
```
```bash
cp .env.example .env        # Linux / macOS
```

| Variable | Uso |
|---|---|
| `SECRET_KEY` | Clave secreta de Django. |
| `DEBUG` | `True` en local, `False` en producción. |
| `DATABASE_URL` | Opcional. Si no se define, se usa MySQL local. Si se define, se usa esa base con SSL obligatorio. |
| `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET` | Credenciales de Cloudinary. |

**Base de datos local (MySQL/XAMPP):** crea una base llamada `QUICKLUNCHBD` y deja `DATABASE_URL` comentada. La conexión (usuario `root`, sin contraseña, `localhost:3306`) se configura en `QUICKLUNCH/settings.py`.

> **Importante:** nunca dejes en tu `.env` local la `DATABASE_URL` de producción. Las migraciones, la carga de datos y las pruebas se ejecutarían contra la base real. Nunca publiques el archivo `.env`.

## 3. Migraciones

```powershell
py manage.py migrate
```

## 4. Carga de datos iniciales

```powershell
py manage.py loaddata datos_iniciales.json
```

Carga 8 productos, 3 menús, el historial de ejemplo y 3 usuarios. Los datos conservan sus identificadores, por lo que **volver a ejecutar el comando sobrescribe** los registros con el mismo `id` (por ejemplo, un producto que hayas deshabilitado volvería a su estado inicial). Ejecútalo solo sobre una base recién migrada.

Los datos registran el nombre de la imagen de cada producto, pero los archivos no se incluyen en el repositorio (`media/` está en `.gitignore`). Esos productos se mostrarán sin foto hasta que cargues una desde el formulario de edición.

## 5. Usuarios y roles

El sistema usa el modelo de usuario estándar de Django:

| Rol | Cómo se representa | Qué puede hacer |
|---|---|---|
| Administrador | `is_staff = True` | Registrar, editar, habilitar y deshabilitar productos; crear y eliminar menús; ver el historial. |
| Trabajador | Usuario autenticado con `is_staff = False` | Consultar productos y menús. Cualquier operación de modificación es denegada. |
| Visitante | Sin sesión | Consultar productos activos y menús. |

Los datos iniciales incluyen los usuarios `admin` (administrador), `Juan` y `Maria` (trabajadores). Sus contraseñas no están documentadas: puedes definirlas con

```powershell
py manage.py changepassword admin
```

o crear un administrador nuevo:

```powershell
py manage.py createsuperuser
```

Un trabajador se crea desde el panel `/admin/` (usuario sin marcar "Staff status"). Usa cuentas y contraseñas ficticias en pruebas.

## 6. Ejecutar el servidor

```powershell
py manage.py runserver
```

Abre http://127.0.0.1:8000/. Rutas principales:

| Ruta | Descripción |
|---|---|
| `/` | Catálogo de productos |
| `/menus/` | Menús por fecha |
| `/acceso-admin/` | Inicio de sesión |
| `/historial/` | Historial (solo administrador) |
| `/admin/` | Panel de administración de Django |

## 7. Pruebas

```powershell
py manage.py test catalogo
```

Las pruebas crean y eliminan su propia base de datos de prueba. Ejecútalas siempre con la base local, no con la de producción.

## Despliegue en Render

Configura estos comandos en el servicio web:

| Campo | Valor |
|---|---|
| Build Command | `pip install -r requirements.txt && python manage.py collectstatic --no-input && python manage.py migrate` |
| Start Command | `gunicorn QUICKLUNCH.wsgi:application` |

Variables de entorno: `SECRET_KEY`, `DEBUG=False`, `DATABASE_URL` (base PostgreSQL de Render) y las tres variables de Cloudinary. Render define `RENDER_EXTERNAL_HOSTNAME` automáticamente.

Los archivos CSS se sirven con WhiteNoise desde `staticfiles/`, generada por `collectstatic`. En `INSTALLED_APPS`, `cloudinary_storage` debe ir **después** de `django.contrib.staticfiles`; en otro orden `collectstatic` no copia ningún archivo y la página se ve sin estilos.
