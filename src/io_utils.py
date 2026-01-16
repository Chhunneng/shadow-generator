"""Image loading and saving utilities for shadow generator."""

from PIL import Image
import numpy as np
from .background_removal import remove_background


def load_foreground(image_path):
    """
    Load foreground image with alpha channel.
    
    Args:
        image_path: Path to foreground image (should have transparency)
        
    Returns:
        PIL Image in RGBA mode
    """
    img = Image.open(image_path)
    
    # Convert to RGBA if not already
    if img.mode != 'RGBA':
        img = img.convert('RGBA')
    
    return img


def load_background(image_path):
    """
    Load background image and convert to RGBA.
    
    Args:
        image_path: Path to background image
        
    Returns:
        PIL Image in RGBA mode
    """
    img = Image.open(image_path)
    
    # Convert to RGBA (add opaque alpha channel if needed)
    if img.mode != 'RGBA':
        img = img.convert('RGBA')
    
    return img


def load_depth(image_path):
    """
    Load depth map as grayscale image.
    
    Args:
        image_path: Path to depth map image
        
    Returns:
        PIL Image in 'L' (grayscale) mode
    """
    img = Image.open(image_path)
    
    # Convert to grayscale if not already
    if img.mode != 'L':
        img = img.convert('L')
    
    return img


def needs_background_removal(image):
    """
    Check if image needs background removal.
    
    An image needs background removal if:
    - It's in RGB mode (no alpha channel), OR
    - It's in RGBA mode but has no actual transparency (all pixels are opaque)
    
    Args:
        image: PIL Image
        
    Returns:
        bool: True if background removal is needed, False otherwise
    """
    # If image is RGB, it needs background removal
    if image.mode == 'RGB':
        return True
    
    # If image is RGBA, check if it has actual transparency
    if image.mode == 'RGBA':
        # Extract alpha channel
        alpha = np.array(image.split()[3])
        # Check if all pixels are opaque (alpha = 255)
        if np.all(alpha == 255):
            return True
    
    # Image has transparency, no removal needed
    return False


def load_foreground_with_auto_removal(image_path):
    """
    Load foreground image and automatically remove background if needed.
    
    This function:
    1. Loads the image
    2. Checks if it has transparency
    3. If no transparency, automatically removes background using GrabCut
    4. Returns RGBA image with transparent background
    
    Args:
        image_path: Path to foreground image
        
    Returns:
        PIL Image in RGBA mode with transparent background
    """
    # Load the image
    img = Image.open(image_path)
    
    # Check if background removal is needed
    if needs_background_removal(img):
        print("No transparency detected. Automatically removing background...")
        # Remove background using GrabCut
        img = remove_background(img)
        print("Background removal complete.")
    else:
        # Image already has transparency, just ensure it's RGBA
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
    
    return img


def save_image(image, output_path):
    """
    Save image to file.
    
    Args:
        image: PIL Image to save
        output_path: Path where to save the image
    """
    image.save(output_path)
    print(f"Saved image to: {output_path}")
