from django.contrib import admin
from .models import ProcessedImage


@admin.register(ProcessedImage)
class ProcessedImageAdmin(admin.ModelAdmin):
    list_display = ['original_filename', 'created_at', 'processing_time']
    list_filter = ['created_at']
    search_fields = ['original_filename']
    readonly_fields = ['created_at']
