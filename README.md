# 🏥 Medical Image Enhancement System

A complete local medical image enhancement system using Django REST Framework backend and React TypeScript frontend. All processing runs locally with Real-ESRGAN, OpenCV, and advanced image processing.

## ✨ Features

- **Local Processing**: No cloud, no external APIs
- **Real-ESRGAN Super-Resolution**: 2x upscaling with AI enhancement
- **CLAHE Contrast Enhancement**: Medical-grade contrast optimization
- **Bilateral Denoising**: Edge-preserving noise removal
- **Modern UI**: React + TypeScript with drag-and-drop upload
- **REST API**: 4 endpoints for image processing
- **Database**: SQLite tracks all processed images
- **GPU Support**: CUDA with CPU fallback
- **Cross-Platform**: Windows, macOS, Linux

## 🚀 Quick Start

### Requirements
- Python 3.13.7+
- Node.js 16+
- 4GB RAM (8GB+ recommended)

### Backend Setup
```powershell
cd d:\IE\backend
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### Frontend Setup (New Terminal)
```powershell
cd d:\IE\frontend
npm install
npm start
```

### Access
- **Frontend**: http://localhost:3000
- **Backend**: http://localhost:8000
- **API**: http://localhost:8000/api/

## 📋 API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/health/` | GET | Server status |
| `/api/enhance/` | POST | Upload & enhance image |
| `/api/images/` | GET | List processed images |
| `/api/images/<id>/` | GET | Get image details |

## 🎨 Enhancement Pipeline

```
Input Image
    ↓
[1] Preprocessing (color normalization)
    ↓
[2] Denoising (bilateral filter)
    ↓
[3] Contrast Enhancement (CLAHE)
    ↓
[4] Super-Resolution (Real-ESRGAN 2x)
    ↓
Enhanced Output Image
```

## 📁 Project Structure

```
IE/
├── backend/
│   ├── backend/          # Django project
│   ├── enhance_app/      # Image processing app
│   ├── media/            # Processed images
│   ├── manage.py
│   └── requirements.txt
│
└── frontend/
    ├── src/
    │   ├── components/   # React components
    │   ├── App.tsx
    │   └── index.tsx
    ├── public/
    └── package.json
```

## 🔧 Configuration

### Backend (backend/backend/settings.py)
```python
CORS_ALLOWED_ORIGINS = ["http://localhost:3000"]
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
```

### Frontend (frontend/src/App.tsx)
```typescript
const response = await fetch('http://localhost:8000/api/enhance/', {
  method: 'POST',
  body: formData,
});
```

## 📊 Supported Formats

- **Input**: JPG, PNG, BMP, TIFF (max 50MB)
- **Output**: PNG (lossless)
- **Recommended**: 512x512 to 2048x2048 pixels

## 🔐 Security & Privacy

✅ All processing runs locally on your device
✅ No cloud, no external APIs
✅ No tracking or analytics
✅ Complete data privacy

## 📈 Performance

| Image Size | Time |
|-----------|------|
| 512x512 | 10-15s |
| 1024x1024 | 30-45s |
| 2048x2048 | 2-3min |

*GPU (CUDA) is 2-3x faster*

## ⚙️ Customization

### Adjust Denoising
Edit `backend/enhance_app/enhance_pipeline.py`:
```python
denoised = cv2.bilateralFilter(image_array, d=9, sigmaColor=75, sigmaSpace=75)
# Increase sigmaColor/sigmaSpace for stronger denoising
```

### Adjust Contrast
```python
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
# Increase clipLimit for more contrast
```

### Adjust Super-Resolution
```python
output, _ = self.model.enhance(image_array, outscale=2, tile=400)
# Change outscale to 3 or 4 for more upscaling
```

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Port 8000 in use | `python manage.py runserver 8001` |
| Port 3000 in use | `PORT=3001 npm start` |
| Module not found | `pip install -r requirements.txt` or `npm install` |
| CORS error | Add frontend URL to `CORS_ALLOWED_ORIGINS` |
| Out of memory | Reduce image size or close other apps |

## 📝 Database

SQLite stores:
- Original filename
- File paths
- Processing time
- Timestamps

Reset database:
```powershell
rm backend/db.sqlite3
python manage.py migrate
```

## 🚀 Production Deployment

1. Change SECRET_KEY in `backend/settings.py`
2. Set DEBUG=False
3. Update ALLOWED_HOSTS
4. Configure CORS for your domain
5. Use Gunicorn + Nginx
6. Enable HTTPS
7. Use PostgreSQL instead of SQLite

## 📚 Resources

- [Django Docs](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [React Docs](https://react.dev/)
- [OpenCV Docs](https://docs.opencv.org/)
- [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN)

---

**Built for medical imaging professionals** 🏥✨

**Ready?** Open http://localhost:3000
