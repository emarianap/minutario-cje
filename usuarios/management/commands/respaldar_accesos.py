"""Copia local verificada de las cuentas antes de migrar sus accesos."""
import hashlib
import json
from datetime import datetime
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.db.migrations.recorder import MigrationRecorder


class Command(BaseCommand):
    help = 'Respaldar usuarios y configuración anterior de accesos sin modificar registros.'
    requires_system_checks = []

    def add_arguments(self, parser):
        parser.add_argument('--destino', default=None)

    def handle(self, *args, **options):
        if not MigrationRecorder(connection).migration_qs.filter(app='usuarios', name='0001_initial').exists():
            raise CommandError('No está registrada usuarios.0001_initial. No migres; comparte esta salida.')
        with transaction.atomic():
            with connection.cursor() as cursor:
                actual = {column.name for column in connection.introspection.get_table_description(cursor, 'usuarios')}
                columns = [name for name in ('id', 'username', 'password', 'is_active', 'minutarios', 'minutario_inicio') if name in actual]
                if not {'id', 'username', 'password', 'is_active'} <= set(columns):
                    raise CommandError('La tabla de usuarios no coincide con la revisión. Sin cambios.')
                names = ', '.join(connection.ops.quote_name(name) for name in columns)
                cursor.execute('SELECT ' + names + ' FROM ' + connection.ops.quote_name('usuarios') + ' ORDER BY id')
                users = [dict(zip(columns, row)) for row in cursor.fetchall()]
        data = {'tabla': 'usuarios', 'usuarios': users, 'AREA_ACL': getattr(settings, 'AREA_ACL', {})}
        folder = Path(options['destino']) if options['destino'] else Path(settings.BASE_DIR).parent.parent / 'respaldos_minutero'
        folder = folder / ('accesos-usuarios-' + datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
        folder.mkdir(parents=True, exist_ok=False)
        target = folder / 'usuarios_antes.json'
        content = json.dumps(data, ensure_ascii=False, indent=2, default=list).encode('utf-8')
        target.write_bytes(content)
        if target.read_bytes() != content:
            raise CommandError('No se pudo verificar la copia. No continúes con la migración.')
        json.loads(target.read_text(encoding='utf-8'))
        (folder / 'SHA256.txt').write_text(hashlib.sha256(content).hexdigest(), encoding='utf-8')
        self.stdout.write(self.style.SUCCESS('RESPALDO DE USUARIOS VERIFICADO'))
        self.stdout.write(str(folder))
        self.stdout.write('No se modificaron cuentas, oficios ni contadores. Conserva esta copia local; contiene datos de autenticación.')
