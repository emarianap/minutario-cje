from django.db import models


class Dependencia(models.Model):
    id = models.BigAutoField(primary_key=True)
    nombre = models.CharField(max_length=255, unique=True)
    dias_rezagados = models.PositiveIntegerField(default=0)
    monto_acumulado = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    numero_casos = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'dependencias'
        verbose_name = 'Dependencia'
        verbose_name_plural = 'Dependencias'

    def __str__(self):
        return self.nombre
