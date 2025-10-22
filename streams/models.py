from django.db import models

class Stream(models.Model):
    # --- Identificación básica ---
    id_stream = models.IntegerField(primary_key=True)  # ID remoto del servidor Xtream
    stream_display_name = models.CharField(max_length=200)
    stream_source = models.TextField(help_text="URL o lista de URLs del stream (m3u8/mp4)")
    stream_icon = models.URLField(max_length=255, null=True, blank=True)
    type = models.CharField(
        max_length=20,
        choices=[
            ("live", "En vivo"),
            ("movie", "Película"),
            ("series", "Serie"),
            ("cam", "Cámara"),
        ],
        default="live",
    )

    # --- Clasificación ---
    category_id = models.IntegerField(null=True, blank=True)
    category_name = models.CharField(max_length=100, null=True, blank=True)

    # --- Información adicional ---
    notes = models.TextField(null=True, blank=True)
    number = models.IntegerField(null=True, blank=True)
    added = models.DateTimeField(null=True, blank=True)
    disponible = models.BooleanField(default=True)

    # --- Sincronización ---
    sincronizado = models.BooleanField(default=False)
    fecha_sincronizacion = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "streams_local"
        verbose_name = "Stream (Copia local)"
        verbose_name_plural = "Streams locales"
        ordering = ["category_id", "id_stream"]

    def __str__(self):
        return f"{self.stream_display_name} ({self.type})"
