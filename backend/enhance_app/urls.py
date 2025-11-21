from django.urls import path
from . import views

app_name = 'enhance_app'

urlpatterns = [
    path('health/', views.health_check, name='health'),
    path('enhance/', views.enhance_image, name='enhance'),
    path('enhance-batch/', views.enhance_batch, name='enhance_batch'),
    path('download-batch/<str:batch_id>/', views.download_batch, name='download_batch'),
    path('images/', views.get_processed_images, name='images'),
    path('images/<int:image_id>/', views.get_processed_image, name='image_detail'),
]
