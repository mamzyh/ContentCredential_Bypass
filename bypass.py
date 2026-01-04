

# Import required libraries:
import subprocess  
import os         
import sys     
from PIL import Image  

def verify_clean(img_path):
    """Check if image has any remaining C2PA metadata"""
    # Run exiftool and grep to search for C2PA/Content Credentials tags
    result = subprocess.run(
        f'exiftool -G1 -a -u "{img_path}" | grep -i "c2pa\\|content credentials"',
        shell=True, capture_output=True, text=True
    )
    # Return True if no metadata found (empty output)
    return not bool(result.stdout.strip())

def nuke_metadata(img_path):
    """Remove all metadata from image, fallback to PNG if needed"""
    try:
        #  Try removing all metadata with exiftool
        print("Attempting ExifTool metadata removal...")
        subprocess.run(
            f'exiftool -all= -xmp:all= -c2pa:all= -overwrite_original "{img_path}"',
            shell=True, check=True, capture_output=True
        )

        #  Verify if metadata was removed
        if verify_clean(img_path):
            print("!! Standard removal successful!")
            return img_path  # Return original path if clean
        else:
            #  Convert to PNG if metadata remains
            print("⚠️ CAI persists - converting to PNG...")
            base = os.path.splitext(img_path)[0]  # Get filename without extension
            output_path = f"{base}_STRIPPED.png"  # New PNG filename
            with Image.open(img_path) as img:  # Open image
                img.save(output_path, format="PNG")  # Save as PNG
            print(f" Created CAI-free PNG: {output_path}")
            return output_path

    # Error handling:
    except subprocess.CalledProcessError as e:  # If exiftool fails
        print(f" ExifTool failed: {e.stderr.decode()}")
        return convert_to_png(img_path)  # Try PNG conversion
    except Exception as e:  # For any other errors
        print(f" Critical error: {str(e)}")
        return None

def convert_to_png(img_path):
    """Convert image to PNG as last resort"""
    try:
        base = os.path.splitext(img_path)[0]  # Get filename without extension
        output_path = f"{base}_FALLBACK.png"  # New filename
        with Image.open(img_path) as img:  # Open image
            img.save(output_path, format="PNG", optimize=True)  # Save as optimized PNG
        print(f"🔄 Created fallback PNG: {output_path}")
        return output_path
    except Exception as e:  # If conversion fails
        print(f" PNG conversion failed: {str(e)}")
        return None

if __name__ == "__main__":
    # Main execution starts here
    script_dir = os.path.dirname(os.path.abspath(__file__))  # Get script location
    input_file = os.path.join(script_dir, "signed.jpg")  # Path to signed.jpg

    if not os.path.exists(input_file):  # Check if file exists
        print(f"X File not found X: {input_file}")
        sys.exit(1)  # Exit with error code

    result = nuke_metadata(input_file)  # Process the image

    # Show final results:
    if result:
        print("\n🔍 Verification:")
        if verify_clean(result):  # Final check
            print(" 100% metadata-free!")
        else:
            print("⚠️ Some metadata may remain (try PNG manually)")
        print(f" Output: {result}")
    else:
        print(" failed")