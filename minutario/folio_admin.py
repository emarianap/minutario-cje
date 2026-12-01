"""Administración de los folios CJE; no modifica otras áreas."""
import json
import logging
import os
import re
import uuid
from pathlib import Path

from django.conf import settings
from django.core import serializers
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import Minuta, MinutaSerie

logger = logging.getLogger(__name__)


def _partes(numero):
    match = re.fullmatch(r'CJE/(\d+)/(\d{4})', numero or '')
    if not match:
        raise ValidationError('El formato del folio no permite liberarlo automáticamente.')
    consecutivo, year = map(int, match.groups())
    if consecutivo < 1:
        raise ValidationError('El consecutivo no es válido.')
    return consecutivo, year


def _comprobar_ultimo(minuta, serie):
    consecutivo, year = _partes(minuta.numero_oficio)
    if serie.year != year or serie.seq != consecutivo:
        raise ValidationError('Solo puedes eliminar el último consecutivo asignado de ese año.')
    # Incluir canceladas; no depende de fechas, filtros ni orden de pantalla.
    for pk, numero in Minuta._base_manager.filter(
        numero_oficio__endswith=f'/{year}'
    ).values_list('pk', 'numero_oficio'):
        n, _ = _partes(numero)
        if n > consecutivo or (n == consecutivo and pk != minuta.pk):
            raise ValidationError('Existe otro folio igual o posterior. No se puede liberar este número.')
    return consecutivo, year


def es_ultimo_liberable(minuta):
    try:
        _, year = _partes(minuta.numero_oficio)
        serie = MinutaSerie.objects.get(year=year)
        _comprobar_ultimo(minuta, serie)
        return True
    except (ValidationError, MinutaSerie.DoesNotExist):
        return False


def archivar_operacion(accion, usuario, motivo, registros, **extras):
    base = Path(settings.BASE_DIR)
    predeterminada = Path(base.anchor) / 'respaldos_minutero' / 'administracion'
    carpeta = Path(getattr(settings, 'MINUTARIO_AUDIT_DIR', predeterminada))
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / (timezone.now().strftime('%Y%m%d-%H%M%S') + '-' + uuid.uuid4().hex + '.json')
    contenido = {
        'estado': 'PREPARADA', 'accion': accion, 'usuario': usuario,
        'motivo': motivo, 'fecha': timezone.now().isoformat(),
        'registros_antes': json.loads(serializers.serialize('json', registros)),
        **extras,
    }
    with ruta.open('x', encoding='utf-8') as archivo:
        json.dump(contenido, archivo, ensure_ascii=False, indent=2)
        archivo.flush()
        os.fsync(archivo.fileno())

    def confirmar():
        try:
            marca = ruta.with_suffix('.confirmada')
            with marca.open('x', encoding='utf-8') as archivo:
                archivo.write('Transacción confirmada: ' + timezone.now().isoformat())
                archivo.flush()
                os.fsync(archivo.fileno())
        except OSError:
            logger.exception('No se pudo confirmar la constancia administrativa %s', ruta)

    transaction.on_commit(confirmar)


def eliminar_y_liberar(pk, folio_confirmado, usuario, motivo):
    motivo = (motivo or '').strip()
    if not motivo or len(motivo) > 1000:
        raise ValidationError('Escribe un motivo de eliminación de hasta 1000 caracteres.')
    candidata = Minuta._base_manager.get(pk=pk)
    _, year = _partes(candidata.numero_oficio)
    with transaction.atomic():
        # El mismo bloqueo que usa la generación, retenido hasta guardar/borrar.
        serie = MinutaSerie.objects.select_for_update().get(year=year)
        minuta = Minuta._base_manager.select_for_update().get(pk=pk)
        if minuta.numero_oficio != folio_confirmado:
            raise ValidationError('El folio cambió. Recarga la página antes de eliminarlo.')
        consecutivo, _ = _comprobar_ultimo(minuta, serie)
        archivar_operacion(
            'ELIMINAR_Y_LIBERAR', usuario, motivo, [minuta, serie],
            contador_anterior=serie.seq, contador_nuevo=consecutivo - 1,
        )
        numero = minuta.numero_oficio
        cantidad, _ = minuta.delete()
        if cantidad != 1:
            raise ValidationError('Hay registros relacionados. Se revierte la eliminación.')
        serie.seq = consecutivo - 1
        serie.save(update_fields=['seq'])
    return numero
