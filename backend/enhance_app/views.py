from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.core.files.base import ContentFile
from django.conf import settings
from django.http import FileResponse
import os
import uuid
from PIL import Image
import io
import time
import zipfile
import shutil
from pathlib import Path

from .serializers import ImageUploadSerializer, ProcessedImageSerializer
from .models import ProcessedImage
from .enhance_pipeline import MedicalImageEnhancer


@api_view(['GET'])
def health_check(request):
    """
    Health check endpoint
    Returns: {"status": "ok"}
    """
    return Response({
        'status': 'ok',
        'message': 'Medical Image Enhancement API is running'
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
def enhance_image(request):
    """
    Main image enhancement endpoint
    
    Expected request:
    - POST /api/enhance/
    - Content-Type: multipart/form-data
    - Body: image file
    
    Returns:
    - Enhanced image file
    - Processing metadata
    """
    try:
        # Validate input
        serializer = ImageUploadSerializer(data=request.FILES)
        if not serializer.is_valid():
            return Response(
                {'error': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Get uploaded image
        uploaded_image = serializer.validated_data['image']
        original_filename = uploaded_image.name

        # Save original for reference
        original_filename_saved = f"original_{uuid.uuid4()}.png"
        original_path = os.path.join(settings.MEDIA_ROOT, 'originals', original_filename_saved)
        os.makedirs(os.path.dirname(original_path), exist_ok=True)
        with open(original_path, 'wb') as f:
            for chunk in uploaded_image.chunks():
                f.write(chunk)

        print(f"Processing image: {original_filename}")

        # Initialize enhancer
        enhancer = MedicalImageEnhancer()

        # Run enhancement pipeline
        enhanced_image, processing_time = enhancer.enhance(original_path)

        # Save enhanced image
        enhanced_filename = f"enhanced_{uuid.uuid4()}.png"
        enhanced_path = os.path.join(settings.MEDIA_ROOT, 'enhanced', enhanced_filename)
        os.makedirs(os.path.dirname(enhanced_path), exist_ok=True)
        enhanced_image.save(enhanced_path)

        # Create database record
        processed_image = ProcessedImage.objects.create(
            original_filename=original_filename,
            original_image=f'originals/{original_filename_saved}',
            enhanced_image=f'enhanced/{enhanced_filename}',
            processing_time=processing_time
        )

        # Prepare response
        enhanced_image_url = f"/media/enhanced/{enhanced_filename}"
        original_image_url = f"/media/originals/{original_filename_saved}"

        return Response({
            'success': True,
            'message': 'Image processed successfully',
            'enhanced_image_url': enhanced_image_url,
            'original_image_url': original_image_url,
            'processing_time': processing_time,
            'record_id': processed_image.id,
            'original_filename': original_filename
        }, status=status.HTTP_200_OK)

    except Exception as e:
        print(f"Error during processing: {str(e)}")
        import traceback
        traceback.print_exc()
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def get_processed_images(request):
    """
    Get list of all processed images
    Returns: List of processed image metadata
    """
    try:
        images = ProcessedImage.objects.all()[:50]  # Last 50
        serializer = ProcessedImageSerializer(images, many=True)
        return Response({
            'success': True,
            'count': len(serializer.data),
            'images': serializer.data
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def get_processed_image(request, image_id):
    """
    Get specific processed image metadata
    """
    try:
        image = ProcessedImage.objects.get(id=image_id)
        serializer = ProcessedImageSerializer(image)
        return Response({
            'success': True,
            'image': serializer.data
        }, status=status.HTTP_200_OK)
    except ProcessedImage.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Image not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def enhance_batch(request):
    """
    Batch image enhancement endpoint - processes multiple images
    
    Expected request:
    - POST /api/enhance-batch/
    - Content-Type: multipart/form-data
    - Body: multiple image files
    
    Returns:
    - Zip file containing all enhanced images
    - Processing metadata
    """
    try:
        # Get all uploaded files
        uploaded_files = request.FILES.getlist('images')
        
        if not uploaded_files:
            return Response({
                'error': 'No images provided'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        print(f"Processing batch of {len(uploaded_files)} images...")
        
        # Create batch processing directory
        batch_id = str(uuid.uuid4())
        batch_dir = os.path.join(settings.MEDIA_ROOT, 'batch', batch_id)
        enhanced_dir = os.path.join(batch_dir, 'enhanced')
        os.makedirs(enhanced_dir, exist_ok=True)
        
        # Initialize enhancer
        enhancer = MedicalImageEnhancer()
        
        # Process each image
        results = []
        total_time = 0
        
        for idx, uploaded_file in enumerate(uploaded_files, 1):
            try:
                original_filename = uploaded_file.name
                print(f"[{idx}/{len(uploaded_files)}] Processing: {original_filename}")
                
                # Save original temporarily
                temp_path = os.path.join(batch_dir, f"temp_{uuid.uuid4()}.png")
                with open(temp_path, 'wb') as f:
                    for chunk in uploaded_file.chunks():
                        f.write(chunk)
                
                # Enhance image
                start_time = time.time()
                enhanced_image, processing_time = enhancer.enhance(temp_path)
                total_time += processing_time
                
                # Save enhanced image with original name
                enhanced_filename = Path(original_filename).stem + '_enhanced.png'
                enhanced_path = os.path.join(enhanced_dir, enhanced_filename)
                enhanced_image.save(enhanced_path, quality=95)
                
                # Clean up temp file
                os.remove(temp_path)
                
                results.append({
                    'original_filename': original_filename,
                    'enhanced_filename': enhanced_filename,
                    'processing_time': processing_time,
                    'status': 'success'
                })
                
            except Exception as e:
                print(f"Error processing {uploaded_file.name}: {str(e)}")
                results.append({
                    'original_filename': uploaded_file.name,
                    'status': 'error',
                    'error': str(e)
                })
        
        # Create zip file
        zip_filename = f"enhanced_images_{batch_id}.zip"
        zip_path = os.path.join(settings.MEDIA_ROOT, 'batch', zip_filename)
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file in os.listdir(enhanced_dir):
                file_path = os.path.join(enhanced_dir, file)
                zipf.write(file_path, arcname=file)
        
        # Prepare response
        zip_url = f"/media/batch/{zip_filename}"
        
        return Response({
            'success': True,
            'message': f'Batch processing completed. {len(uploaded_files)} images processed.',
            'zip_url': zip_url,
            'zip_filename': zip_filename,
            'total_processing_time': total_time,
            'results': results,
            'batch_id': batch_id
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        print(f"Error during batch processing: {str(e)}")
        import traceback
        traceback.print_exc()
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def download_batch(request, batch_id):
    """
    Download processed batch as zip file
    """
    try:
        zip_filename = f"enhanced_images_{batch_id}.zip"
        zip_path = os.path.join(settings.MEDIA_ROOT, 'batch', zip_filename)
        
        if not os.path.exists(zip_path):
            return Response({
                'error': 'Batch not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        return FileResponse(
            open(zip_path, 'rb'),
            as_attachment=True,
            filename=zip_filename,
            content_type='application/zip'
        )
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
