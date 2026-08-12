from django.conf import settings
from django.db import models

from .validators import validate_is_real_image


class Photo(models.Model):
    image = models.ImageField(upload_to="uploads/%Y/%m/", validators=[validate_is_real_image])
    caption = models.CharField(max_length=255, blank=True)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="photos"
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return self.caption or f"Photo #{self.pk}"
