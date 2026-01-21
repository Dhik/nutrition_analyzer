# ============ test_ocr_setup.py ============
import pytesseract
from PIL import Image
import os
import sys

def test_tesseract():
    """Test if Tesseract OCR is working properly"""
    print("=" * 50)
    print("    TESSERACT OCR FUNCTIONALITY TEST")
    print("=" * 50)
    
    try:
        # Test basic Tesseract functionality
        version = pytesseract.get_tesseract_version()
        print(f"✅ Pytesseract working! Version: {version}")
        
        # Create a simple test image with text
        print("\n📝 Creating test image with text...")
        from PIL import Image, ImageDraw, ImageFont
        
        # Create a white image with black text
        img = Image.new('RGB', (400, 100), color='white')
        draw = ImageDraw.Draw(img)
        
        # Try to use a simple font, fallback to default
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()
        
        # Draw text
        text = "Calories: 150\nTotal Fat: 8g\nSodium: 300mg"
        draw.text((10, 10), text, fill='black', font=font)
        
        # Save test image
        test_image_path = "test_nutrition_label.png"
        img.save(test_image_path)
        print(f"✅ Test image created: {test_image_path}")
        
        # Test OCR on the created image
        print("\n🔍 Testing OCR on test image...")
        extracted_text = pytesseract.image_to_string(img, lang='eng')
        print(f"Extracted text: '{extracted_text.strip()}'")
        
        if len(extracted_text.strip()) > 0:
            print("✅ OCR is working correctly!")
            return True
        else:
            print("❌ OCR returned empty text")
            return False
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        
        # Try manual path configuration
        print("\n🔧 Trying manual Tesseract path configuration...")
        
        paths = [
            r'C:\Program Files\Tesseract-OCR\tesseract.exe',
            r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
        ]
        
        for path in paths:
            if os.path.exists(path):
                print(f"📍 Found Tesseract at: {path}")
                pytesseract.pytesseract.tesseract_cmd = path
                try:
                    version = pytesseract.get_tesseract_version()
                    print(f"✅ Tesseract working with manual path! Version: {version}")
                    print(f"\n🔧 Add this to your analyzer/ocr_service.py:")
                    print(f"pytesseract.pytesseract.tesseract_cmd = r'{path}'")
                    return True
                except Exception as e2:
                    print(f"❌ Still failed with path {path}: {e2}")
                    continue
        
        print("❌ Could not configure Tesseract properly")
        return False

def test_existing_images():
    """Test OCR on existing uploaded images"""
    print("\n" + "=" * 50)
    print("    TESTING EXISTING UPLOADED IMAGES")
    print("=" * 50)
    
    media_path = "media/nutrition_images/"
    if not os.path.exists(media_path):
        print(f"❌ Media folder not found: {media_path}")
        return
    
    image_files = [f for f in os.listdir(media_path) 
                   if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    
    if not image_files:
        print("❌ No images found in media folder")
        return
    
    for filename in image_files[:3]:  # Test first 3 images
        image_path = os.path.join(media_path, filename)
        print(f"\n🖼️  Testing: {filename}")
        
        try:
            # Open and analyze image
            img = Image.open(image_path)
            print(f"   📏 Size: {img.size}, Mode: {img.mode}")
            
            # Extract text
            extracted_text = pytesseract.image_to_string(img, lang='eng')
            text_length = len(extracted_text.strip())
            
            print(f"   📝 Extracted text length: {text_length}")
            if text_length > 0:
                print(f"   📄 Preview: {extracted_text.strip()[:100]}...")
                print("   ✅ OCR successful!")
            else:
                print("   ❌ No text extracted")
                
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")

if __name__ == "__main__":
    # Change to backend directory
    if 'backend' not in os.getcwd():
        if os.path.exists('backend'):
            os.chdir('backend')
        else:
            print("❌ Please run this script from the project root or backend directory")
            sys.exit(1)
    
    # Test basic Tesseract functionality
    if test_tesseract():
        print("\n🎉 Tesseract is working properly!")
        
        # Test existing images
        test_existing_images()
        
        print("\n" + "=" * 50)
        print("    RECOMMENDATIONS")
        print("=" * 50)
        print("1. ✅ Tesseract OCR is working")
        print("2. 🔄 Restart your Django server")
        print("3. 📱 Try uploading a clear nutrition label image")
        print("4. 💡 For best results:")
        print("   - Use good lighting")
        print("   - Keep text flat and uncrumpled")
        print("   - Ensure text is clearly readable")
        
    else:
        print("\n❌ Tesseract setup needs attention")
        print("Please check the installation and try again")
    
    print("\n" + "=" * 50)
    input("Press Enter to continue...")