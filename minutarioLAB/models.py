from django.db import models


class MinutaLAB(models.Model):
    numero_oficio = models.CharField(max_length=20, unique=True)
    tipo_oficio = models.CharField(max_length=50)
    fecha = models.DateField()
    enviado_a = models.CharField(max_length=200)
    dependencia = models.CharField(max_length=200)
    elaboro = models.CharField(max_length=150)
    asunto = models.TextField(max_length=500)

    activa = models.BooleanField(default=True)
    motivo_cancelacion = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'minutario_minutaLAB'  # opcional, pero ayuda a fijar el nombre

    def __str__(self):
        return f"{self.numero_oficio} - {self.asunto[:50]}"


class MinutaSerieLAB(models.Model):
    year = models.PositiveIntegerField(unique=True)
    seq = models.PositiveIntegerField(default=0)  # último número usado ese año

    def __str__(self):
        return f"{self.year}: {self.seq}"
