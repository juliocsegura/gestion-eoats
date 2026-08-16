# Gestión de EOATs

Aplicación Django para la gestión de EOATs (herramientas de fin de brazo robótico): bitácora de mantenimiento, catálogo de refacciones, historial de movimientos de estatus y carga de planes de preparación/TPM/CHO.

Este proyecto es la mitad "EOATs" de un sistema más grande, separada en su propia app Django independiente. La mitad de órdenes de moldeo vive en [gestion-moldeo](https://github.com/juliocsegura/gestion-moldeo).

## Capturas

| Búsqueda de EOATs | Bitácora de mantenimiento |
|---|---|
| ![Búsqueda de EOATs](docs/screenshots/lista-eoats.png) | ![Bitácora de mantenimiento](docs/screenshots/bitacora.png) |

| Refacciones | Movimientos |
|---|---|
| ![Refacciones](docs/screenshots/refacciones.png) | ![Movimientos](docs/screenshots/movimientos.png) |

| Plan de carga | Login |
|---|---|
| ![Plan de carga](docs/screenshots/plan.png) | ![Login](docs/screenshots/login.png) |

## Funcionalidad

- Búsqueda y ficha de cada EOAT (status, locación, fotos).
- Bitácora de preventivos.
- Catálogo de refacciones con mínimos/máximos.
- Registro de movimientos de estatus (producción, mantenimiento, disponible, preparación).
- Carga de planes (Excel) y su tablero de seguimiento.

## Stack

Django 5.2, SQLite, pandas/openpyxl para import/export de Excel, Tailwind (CDN) en el front.

## Cómo correrlo local

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo_data   # opcional: carga EOATs, refacciones, bitácora y plan de ejemplo (ficticios)
python manage.py runserver
```

Luego entra a `http://localhost:8000/` — te pedirá login (usa el superusuario que acabas de crear).

## Notas

- `python manage.py seed_demo_data` es idempotente (usa `get_or_create`), así que puedes correrlo varias veces sin duplicar datos. Todos los valores son inventados (números de EOAT, refacciones y ubicaciones ficticios).
- Este repo no incluye base de datos ni fotos reales: la `db.sqlite3` y los archivos de `media/` del proyecto original correspondían a datos operativos reales de una planta y se excluyeron a propósito al separar el proyecto para portafolio.
- `SECRET_KEY`, `DEBUG` y `ALLOWED_HOSTS` se leen de variables de entorno (`DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`) con valores por defecto pensados solo para desarrollo local. Para producción, define esas variables y desactiva `DEBUG`.
