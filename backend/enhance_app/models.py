from django.db import models


class ProcessedImage(models.Model):
    """Model to store metadata about processed images"""
    original_filename = models.CharField(max_length=255)
    original_image = models.ImageField(upload_to='originals/')
    enhanced_image = models.ImageField(upload_to='enhanced/')
    created_at = models.DateTimeField(auto_now_add=True)
    processing_time = models.FloatField(default=0.0)  # in seconds

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Processed: {self.original_filename}"
