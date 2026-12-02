from django.conf import settings
from django.db import models


class Task(models.Model):
    STATUS_RECEPCION = 'recepcion_articulos'
    STATUS_EVALUACION = 'evaluacion_editorial'
    STATUS_CORRECCIONES = 'pendiente_correcciones'
    STATUS_APROBADOS = 'aprobados'
    STATUS_LISTOS = 'listos_publicar'
    STATUS_PUBLICADOS = 'publicados'

    STATUS_CHOICES = [
        (STATUS_RECEPCION, 'Recepción de artículos'),
        (STATUS_EVALUACION, 'Evaluación de editorial'),
        (STATUS_CORRECCIONES, 'Pendiente de correcciones'),
        (STATUS_APROBADOS, 'Aprobados'),
        (STATUS_LISTOS, 'Listos para publicar'),
        (STATUS_PUBLICADOS, 'Publicados'),
    ]

    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=150)
    description = models.TextField()
    drive_link = models.URLField(max_length=500, verbose_name='Enlace de Drive')
    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default=STATUS_RECEPCION,
        verbose_name='Estado',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Tarea"
        verbose_name_plural = "Tareas"
        ordering = ['created_at']


class Feedback(models.Model):
    id = models.AutoField(primary_key=True)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='feedbacks')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback de {self.task_id} - {self.created_at:%d/%m/%Y %H:%M}"

    class Meta:
        verbose_name = "Feedback de tarea"
        verbose_name_plural = "Feedbacks de tareas"
        ordering = ['created_at']
