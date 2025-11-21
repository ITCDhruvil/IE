# 📄 Document Image Enhancement System

Crystal-clear text enhancement for scanned documents using **Tesseract OCR + Text Redraw**. Converts blurry, low-quality scanned documents into sharp, readable text with pure black text on white background.

## ✨ Key Features

### 🎯 Core Enhancement
- **Tesseract OCR**: Extracts text from images with high accuracy
- **Text Redraw**: Redraws text cleanly on white background
- **3x Upscaling**: Enlarges images with Lanczos interpolation
- **Pure Black & White**: Crystal clear text on white background
- **Batch Processing**: Process multiple documents at once
- **ZIP Download**: Download all enhanced images as ZIP

### 🖥️ User Interface
- **Single & Batch Modes**: Toggle between processing one or many images
- **Precise Progress Bar**: Real-time progress with step tracking
- **Per-Image Status**: See which images are done, processing, or failed
- **Drag & Drop**: Easy file upload with preview
- **Auto-Download**: ZIP automatically downloads when ready

### 🔒 Privacy & Performance
- **100% Local Processing**: No cloud, no external APIs
- **Fast Processing**: ~5-10 seconds per document
- **No Data Tracking**: Complete privacy
- **Cross-Platform**: Windows, macOS, Linux

## 🚀 Quick Start

### Requirements
- **Python**: 3.11.9+
- **Node.js**: 16+
- **Tesseract**: Required for OCR (install separately)
- **RAM**: 4GB minimum (8GB recommended)

### 1️⃣ Install Tesseract (Windows)
Download and install from: https://github.com/UB-Mannheim/tesseract/wiki
```
Default path: C:\Program Files\Tesseract-OCR
```

### 2️⃣ Backend Setup
```powershell
cd backend
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 3000
```

### 3️⃣ Frontend Setup (New Terminal)
```powershell
cd frontend
npm install
npm run dev
```

### 4️⃣ Open in Browser
```
http://localhost:3001
```

## 📊 Enhancement Pipeline

```
Input Document
    ↓
[1] Preprocessing (format conversion)
    ↓
[2] Grayscale Conversion
    ↓
[3] 3x Upscaling (Lanczos)
    ↓
[4] Light Denoising (bilateral filter)
    ↓
[5] Moderate Sharpening (unsharp mask)
    ↓
[6] Strong Contrast Boost (CLAHE)
    ↓
[7] Additional Sharpening (kernel filter)
    ↓
[8] Tesseract OCR (text extraction)
    ↓
[9] Text Redraw (clean black text)
    ↓
Enhanced Document (Pure Black & White)
```

## 📁 Project Structure

```
IE/
├── backend/
│   ├── enhance_app/
│   │   ├── enhance_pipeline.py    # Main enhancement logic
│   │   ├── views.py               # API endpoints
│   │   ├── urls.py                # URL routing
│   │   └── models.py              # Database models
│   ├── backend/
│   │   └── settings.py            # Django configuration
│   ├── media/                     # Processed images
│   ├── manage.py
│   └── requirements.txt
│
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── UploadForm.tsx      # Upload interface
    │   │   ├── EnhancedResult.tsx  # Result display
    │   │   └── BatchProgress.tsx   # Progress tracking
    │   ├── app/
    │   │   └── page.tsx            # Main page
    │   └── globals.css
    ├── package.json
    └── next.config.js
```

## 🔌 API Endpoints

### Single Image Enhancement
```
POST /api/enhance/
Content-Type: multipart/form-data

Response:
{
  "success": true,
  "enhanced_image_url": "/media/enhanced/...",
  "original_image_url": "/media/originals/...",
  "processing_time": 7.5,
  "original_filename": "document.png"
}
```

### Batch Processing
```
POST /api/enhance-batch/
Content-Type: multipart/form-data (multiple files)

Response:
{
  "success": true,
  "zip_url": "/media/batch/enhanced_images_xxx.zip",
  "zip_filename": "enhanced_images_xxx.zip",
  "total_processing_time": 45.2,
  "results": [
    {
      "original_filename": "doc1.png",
      "enhanced_filename": "doc1_enhanced.png",
      "processing_time": 7.5,
      "status": "success"
    }
  ]
}
```

### Download Batch
```
GET /api/download-batch/<batch_id>/

Returns: ZIP file download
```

### Health Check
```
GET /api/health/

Response: { "status": "ok" }
```

## 🎨 Enhancement Parameters

Edit `backend/enhance_app/enhance_pipeline.py` to customize:

### Upscaling
```python
scale = 3  # Change to 2, 3, or 4
```

### Denoising
```python
cv2.bilateralFilter(image_array, d=3, sigmaColor=20, sigmaSpace=20)
# Increase sigma values for stronger denoising
```

### Sharpening
```python
cv2.addWeighted(image_array, 1.5, gaussian, -0.5, 0)
# Increase first value (1.5) for more sharpening
```

### Contrast
```python
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
# Increase clipLimit for more contrast
```

### Text Redraw
```python
font_scale = 0.8  # Larger = bigger text
thickness = 2     # Larger = bolder text
```

## 📊 Supported Formats

| Format | Input | Output |
|--------|-------|--------|
| JPG | ✅ | ✅ |
| PNG | ✅ | ✅ |
| BMP | ✅ | ✅ |
| TIFF | ✅ | ✅ |
| Max Size | 50MB | - |
| Quality | Any | 95% |

## ⚡ Performance

| Document Type | Time | Output |
|--------------|------|--------|
| Single page (A4) | 5-10s | Crystal clear |
| 10 pages batch | 50-100s | ZIP download |
| 50 pages batch | 5-10min | ZIP download |

*Times vary based on image quality and size*

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Tesseract not found | Install from: https://github.com/UB-Mannheim/tesseract/wiki |
| Port 3000 in use | Change in `manage.py runserver 3001` |
| Port 3001 in use | Change in `frontend/.env` |
| CORS error | Check `CORS_ALLOWED_ORIGINS` in settings.py |
| Text still blurry | Increase `font_scale` and `thickness` in enhance_pipeline.py |
| Out of memory | Process fewer images at once or close other apps |

## 🔐 Privacy & Security

✅ **100% Local Processing** - No data leaves your device
✅ **No Cloud APIs** - Everything runs locally
✅ **No Tracking** - No analytics or telemetry
✅ **No Account Required** - Just open and use
✅ **Open Source** - Code is transparent

## 📈 Quality Tips

1. **Best Results**: Documents with clear text, good lighting
2. **Avoid**: Heavily damaged, very small text (<8pt)
3. **Batch Processing**: Process 10-50 images at once for efficiency
4. **File Size**: Smaller files process faster
5. **Format**: PNG/BMP better than JPG (lossless)

## 🔧 Advanced Configuration

### Change Backend Port
```powershell
python manage.py runserver 3000  # Default
python manage.py runserver 8000  # Alternative
```

### Change Frontend Port
```powershell
npm run dev -- -p 3001  # Custom port
```

### Disable Tesseract (Use OpenCV Only)
In `enhance_pipeline.py`, comment out Tesseract import and it will fall back to OpenCV processing.

## 📚 Dependencies

### Backend
- Django 4.2+
- Django REST Framework
- OpenCV (cv2)
- Pillow
- pytesseract
- doctr (optional)
- Real-ESRGAN (optional)

### Frontend
- Next.js 14+
- React 18+
- TypeScript
- TailwindCSS
- Lucide Icons

## 🚀 Deployment

### Local Network
1. Find your machine IP: `ipconfig` (Windows)
2. Update `CORS_ALLOWED_ORIGINS` in settings.py
3. Access from other machines: `http://<your-ip>:3001`

### Production
1. Use Gunicorn instead of Django dev server
2. Set DEBUG=False in settings.py
3. Configure proper CORS origins
4. Use HTTPS with SSL certificate
5. Deploy with Docker or cloud platform

## 📝 License

This project is open source and available for personal and commercial use.

## 🤝 Contributing

Found a bug or have a feature request? Feel free to open an issue!

---

**Made for document enhancement professionals** 📄✨

**Ready to enhance?** Open http://localhost:3001
