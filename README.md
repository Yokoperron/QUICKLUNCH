# QuickLunch — Módulo A: Menús y Productos

Aplicación web Django para administrar productos, menús por fecha e historial.

## Requisitos
- Python 3.12 o compatible con las dependencias.
- MySQL/MariaDB local (XAMPP) o PostgreSQL mediante `DATABASE_URL`.
- Git.

## Instalación en Windows
```powershell
git clone https://github.com/Yokoperron/QUICKLUNCH.git
cd QUICKLUNCH
py -m venv .venv
.venv\Scripts\activate
py -m pip install --upgrade pip
pip install -r requirements.txt
```

## Configuración
Copia `.env.example` como `.env` y completa las variables. Nunca publiques `.env` ni credenciales.

Para MySQL local, crea `QUICKLUNCHBD` y configura los datos de conexión en `QUICKLUNCH/settings.py`.

## Migraciones y datos iniciales
```powershell
py manage.py migrate
py manage.py loaddata datos_iniciales.json
```
No cargues repetidamente los datos iniciales sin comprobar si ya existen.

## Usuarios y roles
Se utiliza el usuario estándar de Django: `is_staff=True` representa al administrador; un usuario autenticado sin ese atributo representa al trabajador. Para crear un administrador:
```powershell
py manage.py createsuperuser
```
Usa cuentas y contraseñas ficticias en pruebas.

## Ejecución y pruebas
```powershell
py manage.py runserver
py manage.py test catalogo
```

Accesos: `/`, `/acceso-admin/` y `/admin/`.
Las dependencias están declaradas en `requirements.txt`.


https://quicklunch.onrender.com