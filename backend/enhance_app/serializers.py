from rest_framework import serializers
from .models import ProcessedImage


class ImageUploadSerializer(serializers.Serializer):
    """Serializer for image upload"""
    image = serializers.ImageField()

    def validate_image(self, value):
        """Validate image file"""
        if value.size > 50 * 1024 * 1024:  # 50MB limit
            raise serializers.ValidationError("Image file too large (max 50MB)")
        return value


class ProcessedImageSerializer(serializers.ModelSerializer):
    """Serializer for processed image metadata"""
    class Meta:
        model = ProcessedImage
        fields = ['id', 'original_filename', 'original_image', 'enhanced_image', 'created_at', 'processing_time']
