"""
Text Document Enhancement Pipeline with Real-ESRGAN Super-Resolution
Handles preprocessing, denoising, contrast enhancement, and AI-powered upscaling
"""

import cv2
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
import os
import time
from pathlib import Path
from scipy import ndimage

# Try to import Real-ESRGAN, but don't fail if it's not available
REALESRGAN_AVAILABLE = False
try:
    from basicsr.archs.rrdbnet_arch import RRDBNet
    from realesrgan import RealESRGANer
    REALESRGAN_AVAILABLE = True
    print("✓ Real-ESRGAN imported successfully")
except Exception as e:
    print(f"⚠ Real-ESRGAN not available: {e}")
    print("⚠ Using OpenCV upscaling as fallback")
    REALESRGAN_AVAILABLE = False

# Try to import DocTR for document enhancement
DOCTR_AVAILABLE = False
try:
    from doctr.io import DocumentFile
    from doctr.models import ocr_predictor
    DOCTR_AVAILABLE = True
    print("✓ DocTR imported successfully")
except Exception as e:
    print(f"⚠ DocTR not available: {e}")
    DOCTR_AVAILABLE = False

# Try to import Tesseract OCR
TESSERACT_AVAILABLE = False
try:
    import pytesseract
    from pytesseract import Output
    TESSERACT_AVAILABLE = True
    print("✓ Tesseract OCR imported successfully")
except Exception as e:
    print(f"⚠ Tesseract OCR not available: {e}")
    TESSERACT_AVAILABLE = False


class MedicalImageEnhancer:
    """
    Complete pipeline for text document enhancement:
    1. Load and preprocess image
    2. Convert to grayscale for text processing
    3. Apply Otsu thresholding for text clarity
    4. Denoise using morphological operations
    5. Apply contrast enhancement
    6. Sharpen text edges
    7. Upscale with text-optimized interpolation
    8. Post-process and return
    """

    def __init__(self, model_path=None):
        """
        Initialize the enhancer with DocTR and Real-ESRGAN (if available)
        
        Args:
            model_path: Optional path to custom model
        """
        print("Initializing Document Text Enhancer...")
        
        # Initialize Real-ESRGAN for 2x upscaling
        self.upsampler = None
        if REALESRGAN_AVAILABLE:
            try:
                print("Initializing Real-ESRGAN...")
                # Use RRDBNet architecture for 2x upscaling
                model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=2)
                self.upsampler = RealESRGANer(
                    scale=2,
                    model_path='https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.1/RealESRGAN_x2plus.pth',
                    model=model,
                    tile=400,
                    tile_pad=10,
                    pre_pad=0,
                    half=False  # Use CPU/float32 for compatibility
                )
                print("✓ Real-ESRGAN initialized successfully")
            except Exception as e:
                print(f"⚠ Real-ESRGAN initialization failed: {e}")
                print("Falling back to OpenCV upscaling")
                self.upsampler = None
        else:
            print("⚠ Real-ESRGAN not available, using OpenCV upscaling")
        
        # Initialize DocTR for document enhancement
        self.ocr_model = None
        if DOCTR_AVAILABLE:
            try:
                print("Initializing DocTR OCR model...")
                self.ocr_model = ocr_predictor(pretrained=True)
                print("✓ DocTR initialized successfully")
            except Exception as e:
                print(f"⚠ DocTR initialization failed: {e}")
                self.ocr_model = None
        else:
            print("⚠ DocTR not available")

    def preprocess(self, image_array):
        """
        Preprocess image: convert to proper format, normalize
        
        Args:
            image_array: numpy array of image
            
        Returns:
            Preprocessed image array
        """
        # Convert to RGB if grayscale
        if len(image_array.shape) == 2:
            image_array = cv2.cvtColor(image_array, cv2.COLOR_GRAY2BGR)
        elif len(image_array.shape) == 3 and image_array.shape[2] == 4:  # RGBA
            image_array = cv2.cvtColor(image_array, cv2.COLOR_RGBA2BGR)

        # Ensure uint8
        if image_array.dtype != np.uint8:
            image_array = np.clip(image_array, 0, 255).astype(np.uint8)

        return image_array

    def convert_to_grayscale(self, image_array):
        """
        Convert image to grayscale for text processing
        
        Args:
            image_array: numpy array of image
            
        Returns:
            Grayscale image array
        """
        if len(image_array.shape) == 3:
            gray = cv2.cvtColor(image_array, cv2.COLOR_BGR2GRAY)
        else:
            gray = image_array
        return gray
    
    def apply_adaptive_contrast(self, image_array):
        """
        Apply adaptive contrast enhancement for text visibility
        
        Args:
            image_array: grayscale image array
            
        Returns:
            Contrast-enhanced image array
        """
        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization) for text
        # Use stronger settings for better text clarity
        clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
        enhanced = clahe.apply(image_array)
        
        return enhanced
    
    def denoise(self, image_array):
        """
        Denoise text image using bilateral filtering
        
        Args:
            image_array: grayscale image array
            
        Returns:
            Denoised image array
        """
        # Bilateral filter preserves edges while removing noise
        denoised = cv2.bilateralFilter(image_array, d=5, sigmaColor=50, sigmaSpace=50)
        
        return denoised

    def apply_contrast_enhancement(self, image_array):
        """
        Apply contrast enhancement for text clarity
        
        Args:
            image_array: grayscale image array
            
        Returns:
            Contrast-enhanced image array
        """
        # Apply gentle histogram equalization to preserve original colors
        # Use blending to avoid over-enhancement
        equalized = cv2.equalizeHist(image_array)
        # Blend 70% original + 30% equalized to maintain color pattern
        enhanced = cv2.addWeighted(image_array, 0.7, equalized, 0.3, 0)
        return enhanced.astype(np.uint8)

    def sharpen_text(self, image_array):
        """
        Apply text-optimized sharpening to enhance character edges
        
        Args:
            image_array: grayscale image array
            
        Returns:
            Sharpened image array
        """
        # Very aggressive unsharp mask for maximum text clarity
        gaussian = cv2.GaussianBlur(image_array, (0, 0), 0.5)
        sharpened = cv2.addWeighted(image_array, 2.5, gaussian, -1.5, 0)
        sharpened = np.clip(sharpened, 0, 255).astype(np.uint8)
        
        return sharpened

    def upscale(self, image_array, scale=2):
        """
        AI-powered upscaling using Real-ESRGAN with fallback to Lanczos
        
        Args:
            image_array: grayscale image array
            scale: upscaling factor (default 2x)
            
        Returns:
            Upscaled image array
        """
        # Convert grayscale to BGR for Real-ESRGAN
        if len(image_array.shape) == 2:
            bgr_image = cv2.cvtColor(image_array, cv2.COLOR_GRAY2BGR)
        else:
            bgr_image = image_array
        
        try:
            if self.upsampler is not None:
                print("Upscaling with Real-ESRGAN...")
                upscaled_bgr, _ = self.upsampler.enhance(bgr_image, outscale=scale)
                # Convert back to grayscale if needed
                if len(image_array.shape) == 2:
                    upscaled = cv2.cvtColor(upscaled_bgr, cv2.COLOR_BGR2GRAY)
                else:
                    upscaled = upscaled_bgr
                return upscaled
        except Exception as e:
            print(f"Real-ESRGAN upscaling failed: {e}, using Lanczos fallback")
        
        # Fallback to Lanczos if Real-ESRGAN fails
        print("Upscaling with Lanczos (fallback)...")
        h, w = image_array.shape[:2]
        new_h, new_w = h * scale, w * scale
        
        upscaled = cv2.resize(
            image_array,
            (new_w, new_h),
            interpolation=cv2.INTER_LANCZOS4
        )
        
        return upscaled

    def enhance_with_tesseract(self, image_input):
        """
        Enhance document using Tesseract OCR + text redraw
        Extracts text and redraws it cleanly on white background
        
        Args:
            image_input: PIL Image or file path or numpy array
            
        Returns:
            Enhanced PIL Image and processing time
        """
        start_time = time.time()
        
        try:
            # Load image
            if isinstance(image_input, str):
                image_array = cv2.imread(image_input)
                if image_array is None:
                    raise ValueError(f"Could not read image from {image_input}")
            elif isinstance(image_input, Image.Image):
                image_array = cv2.cvtColor(np.array(image_input), cv2.COLOR_RGB2BGR)
            elif isinstance(image_input, np.ndarray):
                image_array = image_input.copy()
            else:
                raise ValueError("Invalid image input type")

            print("Tesseract: Preprocessing image...")
            image_array = self.preprocess(image_array)
            image_array = self.convert_to_grayscale(image_array)

            print("Tesseract: Upscaling 3x...")
            image_array = self.upscale(image_array, scale=3)

            print("Tesseract: Enhancing for OCR...")
            # Light denoising
            image_array = cv2.bilateralFilter(image_array, d=3, sigmaColor=20, sigmaSpace=20)
            # Moderate sharpening
            gaussian = cv2.GaussianBlur(image_array, (0, 0), 0.8)
            image_array = cv2.addWeighted(image_array, 1.5, gaussian, -0.5, 0)
            image_array = np.clip(image_array, 0, 255).astype(np.uint8)
            # Strong contrast
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            image_array = clahe.apply(image_array)

            print("Tesseract: Extracting text with OCR...")
            # Extract text data with bounding boxes
            data = pytesseract.image_to_data(image_array, output_type=Output.DICT)
            
            # Create white background
            h, w = image_array.shape
            result_image = np.ones((h, w), dtype=np.uint8) * 255
            
            print("Tesseract: Redrawing text cleanly...")
            # Redraw text with clean black font - sharper and bolder
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.8  # Increased from 0.6
            thickness = 2     # Increased from 1
            
            for i in range(len(data['text'])):
                text = data['text'][i].strip()
                if text and data['conf'][i] > 30:  # Only draw if confidence > 30%
                    x, y, w_box, h_box = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
                    # Draw text at original position with better positioning
                    cv2.putText(result_image, text, (x, y + h_box - 2), font, font_scale, 0, thickness)
            
            # Convert to PIL for output
            image_rgb = cv2.cvtColor(result_image, cv2.COLOR_GRAY2RGB)
            enhanced_image = Image.fromarray(image_rgb)

            processing_time = time.time() - start_time
            print(f"Tesseract enhancement completed in {processing_time:.2f} seconds")

            return enhanced_image, processing_time

        except Exception as e:
            print(f"Error in Tesseract enhancement pipeline: {str(e)}")
            import traceback
            traceback.print_exc()
            raise

    def enhance_with_doctr(self, image_input):
        """
        Enhance document using minimal processing - just upscale and sharpen
        
        Args:
            image_input: PIL Image or file path or numpy array
            
        Returns:
            Enhanced PIL Image and processing time
        """
        start_time = time.time()
        
        try:
            # Load image
            if isinstance(image_input, str):
                image_array = cv2.imread(image_input)
                if image_array is None:
                    raise ValueError(f"Could not read image from {image_input}")
            elif isinstance(image_input, Image.Image):
                image_array = cv2.cvtColor(np.array(image_input), cv2.COLOR_RGB2BGR)
            elif isinstance(image_input, np.ndarray):
                image_array = image_input.copy()
            else:
                raise ValueError("Invalid image input type")

            print("Simple Enhancement: Preprocessing image...")
            image_array = self.preprocess(image_array)
            image_array = self.convert_to_grayscale(image_array)

            print("Simple Enhancement: Upscaling 3x...")
            image_array = self.upscale(image_array, scale=3)

            print("Simple Enhancement: Light denoising...")
            # Very light bilateral filter
            image_array = cv2.bilateralFilter(image_array, d=3, sigmaColor=20, sigmaSpace=20)

            print("Simple Enhancement: Moderate sharpening...")
            # Moderate unsharp mask for better clarity
            gaussian = cv2.GaussianBlur(image_array, (0, 0), 0.8)
            image_array = cv2.addWeighted(image_array, 1.5, gaussian, -0.5, 0)
            image_array = np.clip(image_array, 0, 255).astype(np.uint8)

            print("Simple Enhancement: Strong contrast boost...")
            # Stronger CLAHE for better contrast
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            image_array = clahe.apply(image_array)

            print("Simple Enhancement: Additional sharpening pass...")
            # Second sharpening pass for extra clarity
            kernel = np.array([[-1, -1, -1],
                              [-1,  9, -1],
                              [-1, -1, -1]]) / 1.0
            image_array = cv2.filter2D(image_array, -1, kernel)
            image_array = np.clip(image_array, 0, 255).astype(np.uint8)

            # Convert to PIL for output
            if len(image_array.shape) == 2:
                image_rgb = cv2.cvtColor(image_array, cv2.COLOR_GRAY2RGB)
            else:
                image_rgb = cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB)
            enhanced_image = Image.fromarray(image_rgb)

            processing_time = time.time() - start_time
            print(f"Simple enhancement completed in {processing_time:.2f} seconds")

            return enhanced_image, processing_time

        except Exception as e:
            print(f"Error in simple enhancement pipeline: {str(e)}")
            import traceback
            traceback.print_exc()
            raise

    def enhance(self, image_input):
        """
        Complete enhancement pipeline - tries Tesseract OCR first, then DocTR, then OpenCV
        
        Args:
            image_input: PIL Image or file path or numpy array
            
        Returns:
            Enhanced PIL Image and processing time
        """
        # Try Tesseract OCR first if available
        if TESSERACT_AVAILABLE:
            print("Using Tesseract OCR + text redraw enhancement...")
            try:
                return self.enhance_with_tesseract(image_input)
            except Exception as e:
                print(f"Tesseract enhancement failed: {e}, trying DocTR...")
        
        # Try DocTR if available
        if DOCTR_AVAILABLE and self.ocr_model is not None:
            print("Using DocTR-based enhancement...")
            try:
                return self.enhance_with_doctr(image_input)
            except Exception as e:
                print(f"DocTR enhancement failed: {e}, falling back to OpenCV...")
        
        # Fallback to OpenCV pipeline
        start_time = time.time()

        try:
            # Load image
            if isinstance(image_input, str):
                # File path
                image_array = cv2.imread(image_input)
                if image_array is None:
                    raise ValueError(f"Could not read image from {image_input}")
            elif isinstance(image_input, Image.Image):
                # PIL Image
                image_array = cv2.cvtColor(np.array(image_input), cv2.COLOR_RGB2BGR)
            elif isinstance(image_input, np.ndarray):
                # Numpy array
                image_array = image_input.copy()
            else:
                raise ValueError("Invalid image input type")

            print(f"Original image shape: {image_array.shape}")

            # Pipeline steps - OCR-optimized for crisp text
            print("Step 1: Preprocessing...")
            image_array = self.preprocess(image_array)

            print("Step 2: Convert to Grayscale...")
            image_array = self.convert_to_grayscale(image_array)

            print("Step 3: Upscaling (3x with Lanczos)...")
            image_array = self.upscale(image_array, scale=3)

            print("Step 4: Light denoising...")
            # Very light bilateral filter
            image_array = cv2.bilateralFilter(image_array, d=3, sigmaColor=20, sigmaSpace=20)

            print("Step 5: Moderate sharpening...")
            # Moderate unsharp mask for better clarity
            gaussian = cv2.GaussianBlur(image_array, (0, 0), 0.8)
            image_array = cv2.addWeighted(image_array, 1.5, gaussian, -0.5, 0)
            image_array = np.clip(image_array, 0, 255).astype(np.uint8)

            print("Step 6: Strong contrast boost...")
            # Stronger CLAHE for better contrast
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            image_array = clahe.apply(image_array)

            print("Step 7: Additional sharpening pass...")
            # Second sharpening pass for extra clarity
            kernel = np.array([[-1, -1, -1],
                              [-1,  9, -1],
                              [-1, -1, -1]]) / 1.0
            image_array = cv2.filter2D(image_array, -1, kernel)
            image_array = np.clip(image_array, 0, 255).astype(np.uint8)

            print(f"Enhanced image shape: {image_array.shape}")

            # Convert back to PIL Image (grayscale to RGB for consistency)
            if len(image_array.shape) == 2:  # Grayscale
                image_rgb = cv2.cvtColor(image_array, cv2.COLOR_GRAY2RGB)
            else:
                image_rgb = cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB)
            enhanced_image = Image.fromarray(image_rgb)

            processing_time = time.time() - start_time
            print(f"Enhancement completed in {processing_time:.2f} seconds")

            return enhanced_image, processing_time

        except Exception as e:
            print(f"Error in enhancement pipeline: {str(e)}")
            import traceback
            traceback.print_exc()
            raise


def enhance_image_file(input_path, output_path=None):
    """
    Convenience function to enhance an image file
    
    Args:
        input_path: Path to input image
        output_path: Path to save enhanced image (optional)
        
    Returns:
        Enhanced PIL Image and processing time
    """
    enhancer = MedicalImageEnhancer()
    enhanced_image, processing_time = enhancer.enhance(input_path)

    if output_path:
        enhanced_image.save(output_path)
        print(f"Enhanced image saved to {output_path}")

    return enhanced_image, processing_time
