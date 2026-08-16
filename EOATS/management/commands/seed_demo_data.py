from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from datetime import timedelta

from EOATS.models import (
    Eoats, Preventivos, Refacciones, Movimientos, RegistroPlanCargado,
    STATUS_PRODUCCION, STATUS_MANTENIMIENTO, STATUS_DISPONIBLE, STATUS_PREPARACION,
)

LOCACIONES = ['Rack A1', 'Rack A2', 'Rack B1', 'Rack B2', 'Taller Mtto', 'Almacén Central']

EOATS_DEMO = [
    ('21-1000101', 'Rack A1', STATUS_PRODUCCION),
    ('21-1000102', 'Rack A1', STATUS_DISPONIBLE),
    ('21-1000103', 'Rack A2', STATUS_MANTENIMIENTO),
    ('21-1000104', 'Rack A2', STATUS_PREPARACION),
    ('21-1000105', 'Rack B1', STATUS_PRODUCCION),
    ('21-1000106', 'Rack B1', STATUS_DISPONIBLE),
    ('21-1000107', 'Rack B2', STATUS_PRODUCCION),
    ('21-1000108', 'Rack B2', STATUS_MANTENIMIENTO),
    ('21-1000109', 'Taller Mtto', STATUS_PREPARACION),
    ('21-1000110', 'Taller Mtto', STATUS_DISPONIBLE),
    ('21-1000111', 'Almacén Central', STATUS_DISPONIBLE),
    ('21-1000112', 'Almacén Central', STATUS_PRODUCCION),
]

REFACCIONES_DEMO = [
    ('SAP-40001', 'PROV-9001', 'Boquilla de inyección estándar', 'Proveedor Norte', 5, 30, 12),
    ('SAP-40002', 'PROV-9002', 'O-ring de silicón 20mm', 'Proveedor Norte', 20, 100, 55),
    ('SAP-40003', 'PROV-9003', 'Sensor de proximidad inductivo', 'Proveedor Sur', 2, 10, 4),
    ('SAP-40004', 'PROV-9004', 'Cilindro neumático 32mm', 'Proveedor Sur', 1, 8, 3),
    ('SAP-40005', 'PROV-9005', 'Manguera hidráulica 1/2"', 'Proveedor Este', 10, 40, 18),
    ('SAP-40006', 'PROV-9006', 'Kit de sellos para molde', 'Proveedor Oeste', 3, 15, 7),
    ('SAP-40007', 'PROV-9007', 'Rodamiento rígido de bolas 6204', 'Proveedor Norte', 6, 25, 9),
    ('SAP-40008', 'PROV-9008', 'Termopar tipo K', 'Proveedor Sur', 4, 20, 11),
    ('SAP-40009', 'PROV-9009', 'Válvula solenoide 24V', 'Proveedor Este', 2, 12, 5),
    ('SAP-40010', 'PROV-9010', 'Filtro de aire comprimido', 'Proveedor Oeste', 8, 30, 16),
]

PREVENTIVOS_DEMO = [
    ('21-1000103', 'Rack A2', 'Preventivo', 'OP-DEMO-001'),
    ('21-1000108', 'Rack B2', 'Correctivo', 'OP-DEMO-002'),
    ('21-1000104', 'Rack A2', 'Preparacion', 'OP-DEMO-003'),
]


class Command(BaseCommand):
    help = 'Carga datos de ejemplo ficticios para poder probar el sistema (EOATs, refacciones, bitácora, movimientos y plan).'

    def handle(self, *args, **options):
        with transaction.atomic():
            self._seed_eoats()
            self._seed_refacciones()
            self._seed_preventivos()
            self._seed_movimientos()
            self._seed_plan()
        self.stdout.write(self.style.SUCCESS('Datos de ejemplo cargados correctamente.'))

    def _seed_eoats(self):
        for numero, locacion, status in EOATS_DEMO:
            Eoats.objects.get_or_create(
                numero_eoat=numero,
                defaults={'locacion': locacion, 'status': status},
            )
        self.stdout.write(f'  EOATs: {len(EOATS_DEMO)} registros asegurados.')

    def _seed_refacciones(self):
        for sap, proveedor_np, descripcion, proveedor, minimo, maximo, disponible in REFACCIONES_DEMO:
            Refacciones.objects.get_or_create(
                numero_sap=sap,
                defaults={
                    'numero_proveedor': proveedor_np,
                    'descripcion': descripcion,
                    'proveedor': proveedor,
                    'min': minimo,
                    'max': maximo,
                    'locacion': 'Almacén Central',
                    'disponible': disponible,
                    'cu': 12.5,
                    'moneda': 'USD',
                },
            )
        self.stdout.write(f'  Refacciones: {len(REFACCIONES_DEMO)} registros asegurados.')

    def _seed_preventivos(self):
        creados = 0
        for eoat, locacion, tipo, orden in PREVENTIVOS_DEMO:
            _, created = Preventivos.objects.get_or_create(
                numero_orden=orden,
                defaults={
                    'eoat': eoat,
                    'locacion': locacion,
                    'tipo': tipo,
                    'comentarios': 'Registro de ejemplo generado por seed_demo_data.',
                    'maquina': 'M-DEMO-01',
                },
            )
            creados += created
        self.stdout.write(f'  Bitácora (preventivos): {creados} registros nuevos.')

    def _seed_movimientos(self):
        ahora = timezone.now()
        creados = 0
        pares = [
            ('21-1000101', STATUS_DISPONIBLE, STATUS_PRODUCCION),
            ('21-1000106', STATUS_PREPARACION, STATUS_DISPONIBLE),
        ]
        for numero, anterior, nuevo in pares:
            eoat = Eoats.objects.filter(numero_eoat=numero).first()
            if not eoat:
                continue
            _, created = Movimientos.objects.get_or_create(
                eoat=eoat,
                estado_anterior=anterior,
                estado_nuevo=nuevo,
                comentarios='Movimiento de ejemplo generado por seed_demo_data.',
                defaults={'fecha': ahora - timedelta(days=1)},
            )
            creados += created
        self.stdout.write(f'  Movimientos: {creados} registros nuevos.')

    def _seed_plan(self):
        hoy = timezone.now().date()
        registros = [
            ('Maquina-01', '21-1000103', hoy + timedelta(days=3), 'TPM', STATUS_MANTENIMIENTO),
            ('Maquina-02', '21-1000104', hoy + timedelta(days=5), 'PREP', STATUS_PREPARACION),
        ]
        creados = 0
        for maquina, molde, fecha, tipo_plan, status in registros:
            _, created = RegistroPlanCargado.objects.get_or_create(
                maquina=maquina,
                molde=molde,
                tipo_plan=tipo_plan,
                defaults={'fecha': fecha, 'status': status},
            )
            creados += created
        self.stdout.write(f'  Plan cargado: {creados} registros nuevos.')
