from django.conf import settings
from django.db import migrations, models

CHOICES = [('general', 'General'), ('da', 'DA'), ('lab', 'LAB'), ('ut', 'UT'), ('cesdtys', 'CESDTyS')]


def conservar_accesos(apps, schema_editor):
    Usuario = apps.get_model('usuarios', 'Usuario')
    alias = schema_editor.connection.alias
    acl = getattr(settings, 'AREA_ACL', {})
    for user in Usuario.objects.using(alias).filter(minutarios__isnull=True).iterator():
        name = (user.username or '').strip().lower()
        areas = {'general'}
        if name == 'admin':
            areas = {key for key, label in CHOICES}
        else:
            for key, users in acl.items():
                key = str(key).strip().lower()
                if key in dict(CHOICES) and name in {str(u).strip().lower() for u in users}:
                    areas.add(key)
        ordered = [key for key, label in CHOICES if key in areas]
        first = 'general' if name in ('mpazos', 'admin') else next(key for key in ('da', 'ut', 'lab', 'cesdtys', 'general') if key in areas)
        Usuario.objects.using(alias).filter(pk=user.pk).update(minutarios=ordered, minutario_inicio=first)


class Migration(migrations.Migration):
    dependencies = [('usuarios', '0001_initial')]
    operations = [
        migrations.AddField(model_name='usuario', name='minutarios', field=models.JSONField(blank=True, default=None, null=True)),
        migrations.AddField(model_name='usuario', name='minutario_inicio', field=models.CharField(blank=True, choices=CHOICES, default='', max_length=16)),
        migrations.RunPython(conservar_accesos, migrations.RunPython.noop),
    ]
